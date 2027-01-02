"""UTP-048: startup readiness separate from a restorable backup."""
import pytest

from sentinel.core.health.backup_manifest import (
    build_manifest,
    restore_fixture,
    startup_report,
    verify_backup,
)

RECORDS = {"policy.json": b'{"policy":"fixture"}', "audit.json": b'{"events":[1,2]}'}


def _archive(tmp_path):
    archive = tmp_path / "archive"
    archive.mkdir()
    for name, data in RECORDS.items():
        (archive / name).write_bytes(data)
    return archive, build_manifest(archive, sorted(RECORDS))


def test_readiness_and_backup_reported_separately(tmp_path):
    archive, manifest = _archive(tmp_path)
    report = startup_report(config_ok=True, archive=archive, manifest=manifest,
                            expected_entries=sorted(RECORDS))
    assert report["startup_readiness"]["ok"] is True
    assert report["backup"]["valid"] is True
    dest = tmp_path / "restore"
    restored = restore_fixture(archive, manifest, dest,
                               expected_entries=sorted(RECORDS))
    assert restored["restored"] == sorted(RECORDS)
    for name, data in RECORDS.items():
        assert (dest / name).read_bytes() == data


def test_invalid_backup_flagged_and_cannot_replace_state(tmp_path):
    archive, manifest = _archive(tmp_path)
    (archive / "policy.json").write_bytes(b'{"policy":"tampered"}')
    report = startup_report(config_ok=True, archive=archive, manifest=manifest,
                            expected_entries=sorted(RECORDS))
    assert report["startup_readiness"]["ok"] is True  # independent
    assert report["backup"]["valid"] is False
    assert report["backup"]["digest_mismatch"] == ["policy.json"]
    dest = tmp_path / "restore"
    dest.mkdir()
    (dest / "current.json").write_bytes(b"current")
    with pytest.raises(ValueError):
        restore_fixture(archive, manifest, dest, expected_entries=sorted(RECORDS))
    assert (dest / "current.json").read_bytes() == b"current"
    assert not (dest / "policy.json").exists()
    (archive / "policy.json").write_bytes(RECORDS["policy.json"])
    (archive / "audit.json").unlink()
    verdict = verify_backup(archive, manifest, expected_entries=sorted(RECORDS))
    assert verdict["valid"] is False and verdict["missing"] == ["audit.json"]


def test_m16_traversal_and_empty_rejected(tmp_path):
    archive, manifest = _archive(tmp_path)
    with pytest.raises(ValueError):
        verify_backup(archive, manifest, expected_entries=["../secret.txt"])
    with pytest.raises(ValueError):
        verify_backup(archive, manifest, expected_entries=[])
    report = startup_report(config_ok="false", archive=archive, manifest=manifest,
                            expected_entries=sorted(RECORDS))
    assert report["startup_readiness"]["ok"] is False


def test_m16_unhashable_entry_typed_error(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import build_manifest

    with pytest.raises(ValueError):
        build_manifest(tmp_path, [["a.txt"]])


def test_m16_bad_manifest_digest_typed_error(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import verify_backup

    (tmp_path / "a.txt").write_text("x")
    with pytest.raises(ValueError):
        verify_backup(tmp_path, {"a.txt": object()}, expected_entries=["a.txt"])


def test_m16_akia_entry_typed_error(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import verify_backup

    with pytest.raises(ValueError):
        verify_backup(tmp_path, {}, expected_entries=["AKIA1234567890ABCDEF.txt"])


def test_m16_extra_manifest_entry_typed_error(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import build_manifest, verify_backup

    (tmp_path / "a.txt").write_text("x")
    manifest = build_manifest(tmp_path, ["a.txt"])
    manifest["extra.txt"] = "0" * 64
    with pytest.raises(ValueError):
        verify_backup(tmp_path, manifest, expected_entries=["a.txt"])


def test_m16_xoxp_entry_typed_error(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import build_manifest

    with pytest.raises(ValueError):
        build_manifest(tmp_path, ["xoxp1234567890.txt"])


def test_m16_fullwidth_entry_typed_error(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import build_manifest

    with pytest.raises(ValueError):
        build_manifest(tmp_path, ["ａｋｉａ1234567890.txt"])


def test_x3_symlink_ancestor_atomic_and_benign_names(tmp_path):
    archive = tmp_path / "archive"
    (archive / "a" / "b").mkdir(parents=True)
    (archive / "a" / "b" / "c.json").write_bytes(b"deep")
    (archive / "task.json").write_bytes(b"benign")
    names = ["a/b/c.json", "task.json"]
    manifest = build_manifest(archive, names)
    # Deeper symlinked ancestor in destination: refused, nothing outside.
    outside = tmp_path / "outside"
    outside.mkdir()
    dest = tmp_path / "restore"
    dest.mkdir()
    (dest / "a").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError):
        restore_fixture(archive, manifest, dest, expected_entries=names)
    assert not (outside / "b" / "c.json").exists()
    assert not (dest / "task.json").exists()
    # Symlinked ancestor inside the archive: build refuses outside content.
    arch2 = tmp_path / "arch2"
    arch2.mkdir()
    (arch2 / "a").symlink_to(archive / "a", target_is_directory=True)
    with pytest.raises(ValueError):
        build_manifest(arch2, ["a/b/c.json"])
    assert verify_backup(arch2, {"a/b/c.json": manifest["a/b/c.json"]},
                         expected_entries=["a/b/c.json"])["valid"] is False
    # Atomic: later target is an existing directory -> earlier not written.
    dest2 = tmp_path / "restore2"
    (dest2 / "task.json").mkdir(parents=True)
    with pytest.raises(ValueError):
        restore_fixture(archive, manifest, dest2, expected_entries=names)
    assert not (dest2 / "a" / "b" / "c.json").exists()
    # Destination is a file / non-path archive: typed ValueError.
    dest3 = tmp_path / "afile"
    dest3.write_bytes(b"x")
    with pytest.raises(ValueError):
        restore_fixture(archive, manifest, dest3, expected_entries=names)
    with pytest.raises(ValueError):
        build_manifest(12345, names)
    # ./a.json is not a distinct accepted name.
    with pytest.raises(ValueError):
        build_manifest(archive, ["./task.json"])


def test_m16_dot_segment_entry_never_distinct(tmp_path):
    archive = tmp_path / "archive"
    (archive / "sub").mkdir(parents=True)
    (archive / "sub" / "b.json").write_bytes(b"data")
    for names in (["sub/./b.json"], ["sub/b.json", "sub/./b.json"],
                  ["sub/b.json/"], ["sub//b.json"]):
        with pytest.raises(ValueError):
            build_manifest(archive, names)
    assert list(build_manifest(archive, ["sub/b.json"])) == ["sub/b.json"]


def test_muse11_residual_variants_shadow(tmp_path):
    archive = tmp_path / "archive"; archive.mkdir()
    for name in ("akia123.json", "aiza123.json", "signing_key.json", "secretary-1.json", "entry-1.json", "entry_1.json"):
        (archive / name).write_bytes(b"{}")
    for bad in ("akia123.json", "aiza123.json"):
        with pytest.raises(ValueError):
            build_manifest(archive, [bad])
    assert build_manifest(archive, ["signing_key.json", "secretary-1.json"])
    with pytest.raises(ValueError):
        build_manifest(archive, ["entry-1.json", "entry_1.json"])


def test_muse16_temp_symlink_collision_and_segment_screen(tmp_path):
    archive, manifest = _archive(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_bytes(b"outside")
    dest = tmp_path / "restore"
    dest.mkdir()
    (dest / "policy.json.x3tmp").symlink_to(outside)
    with pytest.raises(ValueError):
        restore_fixture(archive, manifest, dest, expected_entries=sorted(RECORDS))
    assert outside.read_bytes() == b"outside"
    assert not (dest / "policy.json").exists()
    for bad in ("akia123/policy.json", "policy.akia123", "a.json.x3tmp"):
        with pytest.raises(ValueError):
            build_manifest(archive, [bad])
