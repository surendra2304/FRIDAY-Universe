"""UTP-048 probe: startup readiness vs restorable backup. Run from Sentinel/."""
import hashlib, json, sys, tempfile
from pathlib import Path
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from sentinel.core.health.backup_manifest import (
        build_manifest, verify_backup, restore_fixture, startup_report)
except ImportError:
    build_manifest=None
check("backup manifest API exists", build_manifest is not None)
if build_manifest:
    tmp=Path(tempfile.mkdtemp(prefix="utp048_"))
    records={"policy.json":b'{"policy":"fixture"}',"audit.json":b'{"events":[1,2]}'}
    archive=tmp/"archive"; archive.mkdir()
    for name,data in records.items(): (archive/name).write_bytes(data)
    manifest=build_manifest(archive, sorted(records))
    # Healthy config reported independently
    rep=startup_report(config_ok=True, archive=archive, manifest=manifest,
                       expected_entries=sorted(records))
    print(rep)
    check("healthy config + valid backup separate sections",
          rep["startup_readiness"]["ok"] is True and rep["backup"]["valid"] is True)
    dest=tmp/"restore"
    restored=restore_fixture(archive, manifest, dest, expected_entries=sorted(records))
    check("isolated restore identical records",
          restored["restored"]==sorted(records)
          and all((dest/n).read_bytes()==d for n,d in records.items()))
    # Mismatched digest
    (archive/"policy.json").write_bytes(b'{"policy":"tampered"}')
    rep2=startup_report(config_ok=True, archive=archive, manifest=manifest,
                        expected_entries=sorted(records))
    check("digest mismatch flagged, readiness still independent",
          rep2["backup"]["valid"] is False and "policy.json" in rep2["backup"]["digest_mismatch"]
          and rep2["startup_readiness"]["ok"] is True)
    dest2=tmp/"restore2"; dest2.mkdir(); (dest2/"current.json").write_bytes(b"current")
    try:
        restore_fixture(archive, manifest, dest2, expected_entries=sorted(records)); raised=None
    except ValueError as e: raised=e
    check("invalid backup cannot replace current state",
          raised is not None and (dest2/"current.json").read_bytes()==b"current"
          and not (dest2/"policy.json").exists())
    # Missing expected entry
    (archive/"policy.json").write_bytes(records["policy.json"])
    (archive/"audit.json").unlink()
    v=verify_backup(archive, manifest, expected_entries=sorted(records))
    check("missing entry flagged", v["valid"] is False and v["missing"]==["audit.json"])
    # Muse 002 residual regressions (claim 8089916668)
    import os
    arch3=tmp/"arch3"; (arch3/"a"/"b").mkdir(parents=True)
    (arch3/"a"/"b"/"c.json").write_bytes(b"x"); (arch3/"task.json").write_bytes(b"t")
    man3=build_manifest(arch3,["a/b/c.json","task.json"])
    check("benign task.json accepted", "task.json" in man3)
    dest3=tmp/"dest3"; dest3.mkdir(); outside=tmp/"outside"; outside.mkdir()
    os.symlink(outside, dest3/"a")
    try:
        restore_fixture(arch3,man3,dest3,expected_entries=["a/b/c.json"]); raised=None
    except ValueError as e: raised=e
    check("deeper symlinked dest ancestor refused, nothing outside",
          raised is not None and not (outside/"b").exists())
    arch4=tmp/"arch4"; arch4.mkdir(); os.symlink(outside, arch4/"a")
    (outside/"c.json").write_bytes(b"y")
    try:
        build_manifest(arch4,["a/c.json"]); raised=None
    except ValueError as e: raised=e
    check("archive nested symlinked ancestor refused", raised is not None)
    arch5=tmp/"arch5"; arch5.mkdir()
    (arch5/"one.json").write_bytes(b"1"); (arch5/"two.json").write_bytes(b"2")
    man5=build_manifest(arch5,["one.json","two.json"])
    dest5=tmp/"dest5"; dest5.mkdir(); (dest5/"two.json").mkdir()
    try:
        restore_fixture(arch5,man5,dest5,expected_entries=["one.json","two.json"]); raised=None
    except ValueError as e: raised=e
    check("partial restore preflighted, earlier entry unwritten",
          raised is not None and not (dest5/"one.json").exists())
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
