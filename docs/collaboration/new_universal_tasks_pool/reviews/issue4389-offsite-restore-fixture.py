"""Run from a disposable checkout with the source-selection and offsite patches applied.

Requirements: Python 3.12 and PyYAML, plus Bash, tar, OpenSSL and coreutils.
No server, credential, real backup, or GitHub job is used.
"""
import gzip
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import yaml

workflow = yaml.safe_load(Path(".github/workflows/fleet-backup.yml").read_text())
steps = {s.get("id") or s.get("name"): s for s in workflow["jobs"]["unify"]["steps"]}
encrypt = steps["encrypt_offsite"]
download = steps["Download the encrypted offsite copy"]
phrase = "synthetic-offsite-fixture-only"
cipher = "friday-backup-offsite.tar.gz.enc"
agents = "FRIDAY INFERENCE MEMORA STRATEX FUTURIS INTELX FORGE SENTINEL CORTEX VYRALX".split()

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    home, server, backups, local, restore, mock = [root / p for p in ("home", "remote", "backups", "local", "restore", "bin")]
    for p in (home, server, backups, local, restore, mock):
        p.mkdir()
    bundle = backups / "20261212T130000Z"
    bundle.mkdir()
    manifest = {"agents": [], "complete": True, "verify": {"failed": 0},
                "requested_agents": agents, "failed_agents": [], "created_at": "2026-12-12T13:00:00Z"}
    for a in agents:
        sub = bundle / a
        sub.mkdir()
        path = sub / "FIXTURE_T1.jsonl.gz"
        path.write_bytes(gzip.compress(json.dumps({"agent": a, "fixture": 1}).encode() + b"\n", mtime=0))
        manifest["agents"].append({"agent": a, "tables": [{"file": str(path.relative_to(bundle)),
                                  "row_count": 1, "sha256": digest(path)}]})
    (bundle / "manifest.json").write_text(json.dumps(manifest))

    def stub(name, body):
        p = mock / name
        p.write_text("#!/bin/bash\n" + body)
        p.chmod(0o755)

    # The workflow still executes its real tar, OpenSSL, sha256sum and shell code.
    # Only transport and privileged path access are replaced. No outbound network.
    stub("ssh", r'''set -eu
cmd="${!#}"
[[ "$cmd" == *openssl* ]]
cmd="${cmd//\/var\/backups\/friday-universe/$FIXTURE_BACKUPS}"
HOME="$FIXTURE_REMOTE" bash -c "$cmd"
''')
    stub("sudo", '''set -eu
[[ "$1" == find || "$1" == tar ]] || exit 91
exec "$@"
''')
    stub("scp", '''set -eu
cp "$FIXTURE_REMOTE/friday-backup-offsite.tar.gz.enc" ./friday-backup-offsite.tar.gz.enc
''')
    output = root / "workflow-output"
    env = {"PATH": str(mock)+":/usr/bin:/bin", "HOME": str(home),
           "FIXTURE_BACKUPS": str(backups), "FIXTURE_REMOTE": str(server),
           "SERVER1_HOST": "fixture.invalid", "GITHUB_OUTPUT": str(output),
           "BACKUP_ARTIFACT_PASSPHRASE": phrase}
    def run(step, **overrides):
        s = re.sub(r"\$\{\{.*?\}\}", "fixture", step["run"])
        return subprocess.run(["bash", "-e", "-c", s], cwd=local,
                              env=env | overrides, capture_output=True, text=True)
    first = run(encrypt)
    assert first.returncode == 0, first
    expected = digest(server / cipher)
    assert output.read_text() == "sha256=" + expected + "\n"
    ok = run(download, EXPECTED_SHA=expected)
    assert ok.returncode == 0 and digest(local / cipher) == expected, ok
    subprocess.run(
        ["bash", "-o", "pipefail", "-c",
         'openssl enc -d -aes-256-cbc -pbkdf2 -pass env:BACKUP_ARTIFACT_PASSPHRASE '
         '-in "$1" | tar xzf - -C "$2"', "restore", str(local / cipher), str(restore)],
        env=env, capture_output=True, check=True,
    )
    recovered = restore / bundle.name
    assert json.loads((recovered / "manifest.json").read_text()) == manifest
    for entry in manifest["agents"]:
        table = entry["tables"][0]
        file = recovered / table["file"]
        assert digest(file) == table["sha256"]
        assert json.loads(gzip.decompress(file.read_bytes())) == {"agent": entry["agent"], "fixture": 1}
    remote = server / cipher
    payload = remote.read_bytes()
    remote.write_bytes(payload[:-1] + bytes([payload[-1] ^ 1]))
    changed = run(download, EXPECTED_SHA=expected)
    assert changed.returncode != 0 and "does not match" in changed.stdout
    assert not output.read_text().splitlines()[0].endswith(digest(remote))
print("Actual tar/OpenSSL and patched digest checks passed: 10 synthetic schemas restored byte-for-byte, tampered transfer rejected.")
