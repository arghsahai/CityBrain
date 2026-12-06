import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import threading
from urllib.request import Request,urlopen
import pytest
from citybrain.live.test_launcher import DemoSession,dependencies


def test_launcher_private_isolated_scoped_offline_session_and_cleanup(tmp_path,monkeypatch):
    monkeypatch.setenv('HERE_API_KEY','DO-NOT-USE-TEST-ONLY')
    assert dependencies()==[]
    with DemoSession(0,parent=tmp_path) as demo:
        directory=demo.directory;private=demo.credentials_file
        assert directory.stat().st_mode&0o777==0o700
        assert private.stat().st_mode&0o777==0o600
        access=json.loads(private.read_text());assert len({access[role]['token'] for role in ('operator','crew','hospital')})==3
        assert len(demo.service.store.rows('fleet'))==2
        assert demo.service.traffic.snapshot()['provider_access']=='DISABLED'
        assert demo.server.server_address[0]=='127.0.0.1'
        thread=threading.Thread(target=demo.server.serve_forever,daemon=True);thread.start()
        try:
            for route in ('control','citizen','crew','hospital'):
                assert urlopen(access['urls'][route]).status==200
            base=access['urls']['control'].rsplit('/',1)[0]
            for role,expected in [('operator','operator'),('crew','crew'),('hospital','hospital')]:
                req=Request(base+'/api/live/session',headers={'Authorization':'Bearer '+access[role]['token']})
                assert json.load(urlopen(req))['role']==expected
        finally:demo.server.shutdown();thread.join()
    assert not directory.exists() and list(tmp_path.iterdir())==[]


def test_launcher_conflicting_port_cleans_only_own_directory(tmp_path):
    sentinel=tmp_path/'preserve';sentinel.write_text('unrelated')
    with socket.socket() as listener:
        listener.bind(('127.0.0.1',0));listener.listen()
        with pytest.raises(OSError):
            with DemoSession(listener.getsockname()[1],parent=tmp_path):pass
    assert list(tmp_path.iterdir())==[sentinel] and sentinel.read_text()=='unrelated'


def test_launcher_cli_logs_no_tokens_and_terminates_cleanly(tmp_path):
    proc=subprocess.Popen([sys.executable,'-m','citybrain.live.test_launcher','--port','0'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    lines=[];private=None
    try:
        while True:
            line=proc.stdout.readline();assert line;lines.append(line)
            if line.startswith('Private access file'):private=Path(line.split(': ',1)[1].strip())
            if line.startswith('Walkthrough:'):break
        access=json.loads(private.read_text());logs=''.join(lines)
        assert all(access[role]['token'] not in logs for role in ('operator','crew','hospital'))
        assert '127.0.0.1' in logs
        proc.send_signal(signal.SIGTERM);out,err=proc.communicate(timeout=10)
        assert proc.returncode==0 and not err and 'disposable state removed' in out
        assert not private.parent.exists()
    finally:
        if proc.poll() is None:proc.kill();proc.communicate()


def test_live_launcher_does_not_require_simulation_client(monkeypatch):
    """A live-only install must start without probing/importing the TraCI client."""
    from citybrain.live import test_launcher
    original=test_launcher.importlib.util.find_spec
    def live_only(name,*args,**kwargs):
        if name=='traci':return None
        return original(name,*args,**kwargs)
    monkeypatch.setattr(test_launcher.importlib.util,'find_spec',live_only)
    assert dependencies()==[]
    with DemoSession(0) as demo:
        assert demo.service.traffic.snapshot()['provider_access']=='DISABLED'
        assert len(demo.service.store.rows('fleet'))==2
