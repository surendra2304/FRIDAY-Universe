"""UTP-152: synthetic secret finding reported without copying content."""
import json

from sentinel.security.synthetic_secret import classify_change_range, scan_local_files

MARKER = "FAKE-SECRET-UTP152-SYNTHETIC-0000"


def test_marked_fixture_detected_redacted_with_location():
    rep = classify_change_range(
        [{"path": "fixture/marked.txt", "content": f"a\nvalue={MARKER}\n"}], MARKER)
    assert rep["status"] == "findings" and rep["finding_count"] == 1
    f = rep["findings"][0]
    assert (f["path"], f["line"]) == ("fixture/marked.txt", 2)
    assert f["matched"] == "[REDACTED]"
    assert MARKER not in json.dumps(rep)


def test_nonsecret_control_unflagged_and_clean():
    rep = classify_change_range(
        [{"path": "fixture/control.txt", "content": "ordinary text\n"}], MARKER)
    assert rep["status"] == "clean" and rep["clean"] is True and rep["findings"] == []


def test_unavailable_never_claims_clean():
    rep = classify_change_range([{"path": "x.txt", "content": None}], MARKER)
    assert rep["status"] == "unavailable" and rep["clean"] is False


def test_blank_marker_invalid_not_clean():
    rep = classify_change_range([{"path": "x.txt", "content": "y"}], "")
    assert rep["status"] == "invalid_input" and rep["clean"] is False


def test_change_range_limits_classification():
    content = f"{MARKER}\nclean line\n"
    rep = classify_change_range(
        [{"path": "f.txt", "content": content, "lines": (2, 2)}], MARKER)
    assert rep["status"] == "clean"


def test_scan_local_files_missing_is_unavailable(tmp_path):
    (tmp_path / "marked.txt").write_text(f"x {MARKER}\n")
    rep = scan_local_files(["marked.txt", "absent.txt"], MARKER, root=str(tmp_path))
    assert rep["finding_count"] == 1
    assert rep["status"] == "unavailable" and rep["clean"] is False
    assert MARKER not in json.dumps(rep)


def test_m16_blank_marker():
    assert classify_change_range([], " ")["status"] == "invalid_input"


def test_m16_scan_local_files_none_paths_invalid():
    for bad in (None, "x.txt", 123):
        rep = scan_local_files(bad, MARKER)
        assert rep["status"] == "invalid_input" and rep["clean"] is False


# --- Regressions for verdicts 6507214461 / 6506461359 (PR #4807) ---

def test_range_beyond_eof_never_clean():
    for rng in ((5, 9), (3, 3)):
        rep = classify_change_range(
            [{"path": "f.txt", "content": f"{MARKER}\nx\n", "lines": rng}], MARKER)
        assert rep["status"] == "unavailable" and rep["clean"] is False
        assert rep["scanned"] == 0
        assert rep["unavailable"][0]["reason"] == "line_range_beyond_eof"


def test_padded_marker_normalized_and_detected():
    rep = classify_change_range(
        [{"path": "f.txt", "content": f"value={MARKER}\n"}], f"  {MARKER}  ")
    assert rep["status"] == "findings" and rep["finding_count"] == 1
    assert MARKER not in json.dumps(rep)


def test_newline_and_surrogate_marker_invalid_not_crash():
    for bad in ("a\nb", "\ud800abc", "x" * 513, 123, None):
        rep = classify_change_range([{"path": "f.txt", "content": "x"}], bad)
        assert rep["status"] == "invalid_input" and rep["clean"] is False


def test_line_range_strict_exact_ints():
    for rng in ({"a": 1}, "12", (True, True), (1.0, 2.0), (2, 1), (0, 1), (1,)):
        rep = classify_change_range(
            [{"path": "f.txt", "content": MARKER, "lines": rng}], MARKER)
        assert rep["status"] == "unavailable" and rep["clean"] is False
        assert rep["unavailable"][0]["reason"] == "invalid_line_range"


def test_scan_local_files_bad_entry_and_root_typed(tmp_path):
    rep = scan_local_files([123], MARKER, root=str(tmp_path))
    assert rep["status"] == "unavailable" and rep["clean"] is False
    rep = scan_local_files(["x.txt"], MARKER, root=123)
    assert rep["status"] == "invalid_input" and rep["clean"] is False
    rep = scan_local_files(["x.txt"], MARKER, root=str(tmp_path / "absent"))
    assert rep["status"] == "invalid_input" and rep["clean"] is False


def test_surrogate_path_and_label_never_echoed():
    rep = classify_change_range(
        [{"path": "\ud800p.txt", "content": "x"}], MARKER)
    assert rep["status"] == "unavailable" and rep["clean"] is False
    json.dumps(rep).encode("utf-8")  # strict encode must not crash
    rep = classify_change_range(
        [{"path": "f.txt", "content": MARKER}], MARKER, marker_label="\ud800lab")
    assert rep["status"] == "invalid_input" and rep["clean"] is False


def test_label_bounded_exact_str_not_stringified():
    for bad in ("L" * 1_000_000, object(), 123, "", "token=abc123xyz"):
        rep = classify_change_range(
            [{"path": "f.txt", "content": MARKER}], MARKER, marker_label=bad)
        assert rep["status"] == "invalid_input" and rep["clean"] is False
    rep = classify_change_range(
        [{"path": "f.txt", "content": MARKER}], MARKER, marker_label="token-1")
    assert rep["status"] == "findings" and rep["marker_label"] == "token-1"


def test_root_confinement_traversal_and_absolute(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (tmp_path / "outside.txt").write_text(MARKER)
    (root / "inside.txt").write_text("ordinary\n")
    for escape in ("../outside.txt", str(tmp_path / "outside.txt")):
        rep = scan_local_files([escape], MARKER, root=str(root))
        assert rep["status"] == "unavailable" and rep["clean"] is False
        assert rep["finding_count"] == 0
        assert rep["unavailable"][0]["reason"] == "outside_root"
    rep = scan_local_files(["inside.txt"], MARKER, root=str(root))
    assert rep["status"] == "clean" and rep["clean"] is True


def test_content_and_findings_bounded():
    rep = classify_change_range(
        [{"path": "f.txt", "content": "x" * 5_000_000}], MARKER)
    assert rep["status"] == "unavailable" and rep["clean"] is False
    assert rep["unavailable"][0]["reason"] == "content_too_large"
    rep = classify_change_range(
        [{"path": "f.txt", "content": " ".join(["FAKE1"] * 100_000)}], "FAKE1")
    assert rep["status"] == "findings"
    assert rep["finding_count"] == 1000 and rep["truncated"] is True
    assert "FAKE1" not in json.dumps(rep)


def test_entries_container_and_hostile_types_typed():
    for bad in ("junk", {"path": "f"}, 123, None):
        rep = classify_change_range(bad, MARKER)
        assert rep["status"] == "invalid_input" and rep["clean"] is False

    class HostileDict(dict):
        def get(self, *a, **k):
            raise RuntimeError("secret-text-xyz")

    rep = classify_change_range(
        [HostileDict(path="f.txt", content="x")], MARKER)
    assert rep["status"] == "unavailable" and rep["clean"] is False
    assert "secret-text-xyz" not in json.dumps(rep)
    rep = classify_change_range(
        [{"path": "f.txt", "content": "x", "extra": 1}], MARKER)
    assert rep["status"] == "unavailable" and rep["clean"] is False


def test_muse11_credential_path_not_echoed():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        rep = classify_change_range([{"path": bad, "content": f"x {MARKER}\n"}], MARKER)
        assert bad not in json.dumps(rep) and rep["clean"] is False
