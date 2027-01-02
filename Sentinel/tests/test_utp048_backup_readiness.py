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


def test_restore_deeper_symlinked_ancestor_refused(tmp_path):
    import os
    archive = tmp_path / "archive"
    (archive / "a" / "b").mkdir(parents=True)
    (archive / "a" / "b" / "c.json").write_bytes(b"x")
    manifest = build_manifest(archive, ["a/b/c.json"])
    dest = tmp_path / "dest"
    dest.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    os.symlink(outside, dest / "a")
    with pytest.raises(ValueError):
        restore_fixture(archive, manifest, dest, expected_entries=["a/b/c.json"])
    assert not (outside / "b").exists()


def test_archive_nested_symlinked_ancestor_refused(tmp_path):
    import os
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "c.json").write_bytes(b"y")
    archive = tmp_path / "archive"
    archive.mkdir()
    os.symlink(outside, archive / "a")
    with pytest.raises(ValueError):
        build_manifest(archive, ["a/c.json"])
    verdict = verify_backup(archive, {"a/c.json": "0" * 64},
                            expected_entries=["a/c.json"])
    assert verdict["valid"] is False and verdict["missing"] == ["a/c.json"]


def test_partial_restore_preflighted(tmp_path):
    archive = tmp_path / "archive"
    archive.mkdir()
    (archive / "one.json").write_bytes(b"1")
    (archive / "two.json").write_bytes(b"2")
    manifest = build_manifest(archive, ["one.json", "two.json"])
    dest = tmp_path / "dest"
    dest.mkdir()
    (dest / "two.json").mkdir()
    with pytest.raises(ValueError):
        restore_fixture(archive, manifest, dest,
                        expected_entries=["one.json", "two.json"])
    assert not (dest / "one.json").exists()


def test_benign_names_accepted_secret_names_refused(tmp_path):
    for benign in ("task.json", "secretary.json", "signing_key.json"):
        (tmp_path / benign).write_bytes(b"x")
        assert build_manifest(tmp_path, [benign])
    for shaped in ("sk-proj-123456.txt", "api_key.txt", "my_secret.txt",
                   "%73%6b-proj-123.txt", "ѕk-proj-123.txt", "s-k-proj.txt"):
        with pytest.raises(ValueError):
            build_manifest(tmp_path, [shaped])


def test_hostile_and_unbounded_inputs_typed(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"x")

    class Hostile:
        def __iter__(self):
            raise KeyboardInterrupt("caller-text")

    for bad in (Hostile(), (n for n in ["a.txt"]), ["a.txt"] * 1001,
                ["A.txt", "a.txt"], ["a", "a/b.txt"]):
        with pytest.raises(ValueError):
            build_manifest(tmp_path, bad)
    with pytest.raises(ValueError):
        verify_backup(tmp_path, {f"x{i}.txt": "0" * 64 for i in range(1001)},
                      expected_entries=["a.txt"])


def test_oversize_entry_refused(tmp_path):
    from sentinel.core.health.backup_manifest import MAX_FILE_BYTES
    (tmp_path / "big.bin").write_bytes(b"\0" * (MAX_FILE_BYTES + 1))
    with pytest.raises(ValueError):
        build_manifest(tmp_path, ["big.bin"])


def test_m16_bare_credential_names_refused(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import build_manifest
    for bad in ("key", "auth", "pwd", "access_key", "a" * 31 + "1"):
        with pytest.raises(ValueError):
            build_manifest(tmp_path, [bad])
    (tmp_path / "signing_key.json").write_bytes(b"x")
    assert build_manifest(tmp_path, ["signing_key.json"])


def test_m16_separator_secret_and_benign_labels(tmp_path):
    import pytest
    from sentinel.core.health.backup_manifest import build_manifest
    for bad in ("s.e.c.r.e.t", "s_e_c_r_e_t", "s-e-c-r-e-t", "auth-1", "key-1"):
        with pytest.raises(ValueError):
            build_manifest(tmp_path, [bad])
    for benign in ("token-1", "password-1", "api-key-1"):
        (tmp_path / benign).write_bytes(b"x")
        assert build_manifest(tmp_path, [benign])
