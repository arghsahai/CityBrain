import io
import json
from pathlib import Path
import socket
from types import SimpleNamespace
import zipfile

import pytest
from tools.start_v6_local import check_port, ensure_environment, wait_ready
from tools.build_v6_test_bundle import build


def test_existing_non_environment_and_symlink_are_preserved(tmp_path):
    folder = tmp_path / '.venv-v6'
    folder.mkdir()
    marker = folder / 'my-work.txt'
    marker.write_text('preserve me')
    with pytest.raises(ValueError, match='preserved'):
        ensure_environment(tmp_path)
    assert marker.read_text() == 'preserve me'
    other = tmp_path / 'other'
    other.mkdir()
    (other / '.venv-v6').symlink_to(folder, target_is_directory=True)
    with pytest.raises(ValueError, match='symbolic link'):
        ensure_environment(other)
    assert marker.read_text() == 'preserve me'


def test_occupied_port_is_not_replaced():
    with socket.socket() as owner:
        owner.bind(('127.0.0.1', 0))
        owner.listen()
        port = owner.getsockname()[1]
        with pytest.raises(ValueError, match='Nothing was stopped'):
            check_port(port)
        assert owner.getsockname()[1] == port


def test_readiness_does_not_claim_success_for_failed_or_foreign_server(monkeypatch):
    with pytest.raises(ValueError, match='exited'):
        wait_ready(SimpleNamespace(poll=lambda: 1), 12345)
    monkeypatch.setattr('tools.start_v6_local.urlopen', lambda *a, **k: io.BytesIO(json.dumps(dict(test=False,simulation='RUNNING')).encode()))
    with pytest.raises(ValueError, match='did not become ready'):
        wait_ready(SimpleNamespace(poll=lambda: None), 12345, timeout=.01)


def test_bundle_is_self_contained_source_not_credentials_or_research(tmp_path):
    path = tmp_path / 'test.zip'
    manifest = build(path)
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        assert 'CityBrain-V6/simulation/chennai/network/chennai.net.xml' in names
        assert 'CityBrain-V6/Start-CityBrain-V6.command' in names
        assert archive.getinfo('CityBrain-V6/Start-CityBrain-V6.command').external_attr >> 16 & 0o111
        assert not any(any(s in name for s in ('.git/', 'experiments/', '.venv', '__pycache__', 'PRIVATE-TEST', '.env')) for name in names)
        import hashlib
        for name, digest in manifest['files'].items():
            assert hashlib.sha256(archive.read('CityBrain-V6/' + name)).hexdigest() == digest
    before = path.read_bytes()
    with pytest.raises(ValueError, match='already exists'):
        build(path)
    assert path.read_bytes() == before
