"""UTP-278 probe: artifact manifest. Run from Forge/."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.selfrepair.artifact_manifest import ArtifactStore
except ImportError:
    ArtifactStore = None

check("artifact manifest API exists", ArtifactStore is not None)
if ArtifactStore:
    with tempfile.TemporaryDirectory() as tmp:
        store = ArtifactStore(Path(tmp) / "root")
        store.store("owned_script.py", b"print(19 * 2)\n")
        manifest = store.read_manifest("owned_script.py")
        out = subprocess.run(
            [sys.executable, str(Path(tmp) / "root" / "owned_script.py")],
            capture_output=True, text=True, timeout=30)
        path = Path(tmp) / "root" / "owned_script.py"
        data = bytearray(path.read_bytes())
        data[6] = ord("8")
        path.write_bytes(bytes(data))
        changed = store.read_manifest("owned_script.py")
        print(manifest, out.stdout.strip(), changed)
        check("manifest valid + script prints 38",
              manifest["valid"] is True and out.stdout.strip() == "38")
        check("changed bytes refused", changed["valid"] is False
              and changed["reason"] == "changed_bytes")
        check("out-of-root refused",
              store.store("../escape.py", b"x")["stored"] is False
              and not (Path(tmp) / "escape.py").exists())

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
