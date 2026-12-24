"""UTP-278: artifact manifest readback integrity."""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from app.selfrepair.artifact_manifest import ArtifactStore

SCRIPT = b"print(19 * 2)\n"


def _store(tmp):
    store = ArtifactStore(Path(tmp) / "root")
    store.store("owned_script.py", SCRIPT)
    return store


def test_manifest_serializes_with_verified_digest():
    with tempfile.TemporaryDirectory() as tmp:
        result = _store(tmp).read_manifest("owned_script.py")
        assert result["valid"] is True
        manifest = result["manifest"]
        assert json.loads(json.dumps(manifest)) == manifest
        assert manifest["digest"] == hashlib.sha256(SCRIPT).hexdigest()
        assert manifest["size"] == len(SCRIPT)


def test_owned_script_prints_38():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        path = Path(tmp) / "root" / "owned_script.py"
        out = subprocess.run([sys.executable, str(path)],
                             capture_output=True, text=True, timeout=30)
        assert out.stdout.strip() == "38"
        assert store.read_manifest("owned_script.py")["valid"] is True


def test_missing_and_changed_refused():
    with tempfile.TemporaryDirectory() as tmp:
        store = _store(tmp)
        path = Path(tmp) / "root" / "owned_script.py"
        changed = bytearray(path.read_bytes())
        changed[6] = ord("8")  # same length, different bytes
        path.write_bytes(bytes(changed))
        result = store.read_manifest("owned_script.py")
        assert result["valid"] is False
        assert result["reason"] == "changed_bytes"
        path.unlink()
        result = store.read_manifest("owned_script.py")
        assert result["valid"] is False
        assert result["reason"] == "missing_file"


def test_out_of_root_refused_creates_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        store = ArtifactStore(Path(tmp) / "root")
        result = store.store("../escape.py", SCRIPT)
        assert result["stored"] is False
        assert result["reason"] == "out_of_root"
        assert not (Path(tmp) / "escape.py").exists()


def test_empty_dot_root_name_refused_typed():
    with tempfile.TemporaryDirectory() as tmp:
        store = ArtifactStore(Path(tmp) / "root")
        for bad in ("", ".", "   ", "./"):
            result = store.store(bad, b"x")
            assert result["stored"] is False, bad
