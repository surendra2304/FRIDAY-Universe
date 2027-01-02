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
    from sentinel.security.synthetic_secret import classify_change_range
    assert classify_change_range([]," ")["status"]=="invalid_input"


def test_m16_scan_local_files_none_paths_invalid():
    for bad in (None, "x.txt", 123):
        rep = scan_local_files(bad, MARKER)
        assert rep["status"] == "invalid_input" and rep["clean"] is False


def test_m16_marker_never_copied():
    rep = classify_change_range(
        [{"path": "f.txt", "content": MARKER}], MARKER)
    assert rep["finding_count"] == 1
    assert MARKER not in json.dumps(rep)
