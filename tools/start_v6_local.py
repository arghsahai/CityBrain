"""Set up and run the disposable V6 TEST app; usable without Git or Codex CLI."""
import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
import venv
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


def ensure_environment(root):
    """Only our dedicated venv may be initialized; never replace user data."""
    directory = root / '.venv-v6'
    if directory.is_symlink():
        raise ValueError('.venv-v6 is a symbolic link; preserved. Use a dedicated environment in a new extracted folder.')
    if directory.exists() and not (directory / 'pyvenv.cfg').is_file():
        raise ValueError('.venv-v6 exists but is not a virtual environment; preserved. Rename it yourself or use a new extracted folder.')
    if not directory.exists():
        print('Preparing the dedicated .venv-v6 environment…', flush=True)
        venv.EnvBuilder(with_pip=True).create(directory)
    python = directory / 'bin/python'
    if not python.is_file():
        raise ValueError('The existing .venv-v6 is incomplete; preserved. Use a new extracted folder.')
    version = subprocess.check_output([str(python), '-c', 'import sys; print("%d.%d"%sys.version_info[:2])'], text=True).strip()
    if version != '3.12':
        raise ValueError('The existing .venv-v6 uses another Python version; preserved. Use a new extracted folder with Python 3.12.')
    probe = """import importlib.metadata as m,sys
assert sys.version_info[:2]==(3,12)
for name in ('eclipse-sumo','sumolib','traci'):assert m.version(name)=='1.27.1'
assert (3,6)<=tuple(map(int,m.version('pyproj').split('.')[:2]))<(4,0)
"""
    if subprocess.run([str(python), '-c', probe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        print('Installing the declared free runtime dependencies from PyPI (first setup may take a few minutes)…', flush=True)
        subprocess.run([str(python), '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', '--index-url', 'https://pypi.org/simple', '-r', str(root / 'requirements-v6.txt')], check=True)
        subprocess.run([str(python), '-c', probe], check=True)
    return python


def check_port(port):
    with socket.socket() as sock:
        if sock.connect_ex(('127.0.0.1', port)) == 0:
            raise ValueError(f'Port {port} is already in use. Nothing was stopped. Close your previous TEST terminal, or run with --port 8787.')


def wait_ready(process, port, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise ValueError('The application exited before it was ready. Read the startup message above; check SUMO, dependencies and port.')
        try:
            with urlopen(f'http://127.0.0.1:{port}/api/v6/state', timeout=1) as response:
                state = json.load(response)
            if state.get('test') is True and state.get('simulation') == 'RUNNING':
                return
        except (OSError, URLError, ValueError):
            pass
        time.sleep(.2)
    raise ValueError('SUMO/application did not become ready within 30 seconds. No successful launch is claimed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8786)
    parser.add_argument('--no-open', action='store_true', help='Print URLs without opening a browser (also used for Linux verification)')
    parser.add_argument('--traffic',choices=['normal','moderate','heavy','queue'])
    parser.add_argument('--priority',action='store_true')
    args = parser.parse_args()
    if args.priority and not args.traffic:
        parser.error('--priority needs a --traffic scenario')
    if sys.version_info[:2] != (3, 12):
        parser.error('Use native Python 3.12; this setup was not verified with another Python version.')
    if not 1 <= args.port <= 65535:
        parser.error('Use a port from 1 through 65535')
    process = None
    try:
        check_port(args.port)
        python = ensure_environment(ROOT)
        env = os.environ.copy()
        env['PATH'] = str(python.parent) + os.pathsep + env.get('PATH', '')
        env.pop('PYTHONPATH', None)
        print('Starting LOCAL SYNTHETIC TEST. No login, real dispatch, paid providers or physical control.', flush=True)
        command = [str(python), '-m', 'citybrain.v6', '--local-test', '--port', str(args.port)]
        if args.traffic:
            command.extend(['--traffic', args.traffic])
        if args.priority:
            command.append('--priority')
        process = subprocess.Popen(command, cwd=ROOT, env=env, start_new_session=True)
        wait_ready(process, args.port)
        urls = [f'http://127.0.0.1:{args.port}/{role}' for role in ('citizen', 'crew', 'hospital', 'control')]
        print('\nREADY — open Citizen and Crew in separate tabs. Keep this terminal open. Ctrl-C stops this TEST session.', flush=True)
        for url in urls:
            print(url, flush=True)
        if not args.no_open:
            for url in urls[:2]:
                if not webbrowser.open_new_tab(url):
                    print('Browser could not be opened automatically; paste the printed URL into current Chrome.', flush=True)
        return process.wait()
    except KeyboardInterrupt:
        print('\nStopping the owned TEST session…', flush=True)
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print('CityBrain could not start: ' + str(error), file=sys.stderr, flush=True)
        return 1
    finally:
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                print('Forced stop after timeout; automatic disposable-file cleanup is not confirmed.', file=sys.stderr)


if __name__ == '__main__':
    def stop(*_):
        raise KeyboardInterrupt
    for name in ('SIGTERM', 'SIGHUP'):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), stop)
    raise SystemExit(main())
