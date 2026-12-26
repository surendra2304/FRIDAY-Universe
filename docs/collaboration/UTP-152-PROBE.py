"""UTP-152 probe: synthetic secret finding, redacted. Local fixtures only."""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "Sentinel"))
from sentinel.security.synthetic_secret import classify_change_range, scan_local_files

MARKER = "FAKE-SECRET-UTP152-SYNTHETIC-0000"
checks = []
def check(name, cond):
    checks.append((name, bool(cond))); print(("PASS" if cond else "FAIL"), name)

entries = [
    {"path": "fixture/marked.txt", "content": f"line one\nvalue = {MARKER}\nline three\n"},
    {"path": "fixture/control.txt", "content": "ordinary nonsecret control text\n"},
]
rep = classify_change_range(entries, MARKER)
blob = json.dumps(rep)
check("marked fixture detected once", rep["status"] == "findings" and rep["finding_count"] == 1)
check("location identified", rep["findings"][0]["path"] == "fixture/marked.txt" and rep["findings"][0]["line"] == 2)
check("raw marker absent from serialized output", MARKER not in blob)
check("matched content redacted", rep["findings"][0]["matched"] == "[REDACTED]")
check("nonsecret control unflagged", all(f["path"] != "fixture/control.txt" for f in rep["findings"]))
clean = classify_change_range([entries[1]], MARKER)
check("control-only scan clean", clean["status"] == "clean" and clean["clean"] is True)
unavail = classify_change_range([{"path": "fixture/missing.txt", "content": None}], MARKER)
check("unavailable never clean", unavail["status"] == "unavailable" and unavail["clean"] is False)
blank = classify_change_range(entries, "  ")
check("blank marker invalid, not clean", blank["status"] == "invalid_input" and blank["clean"] is False)
ranged = classify_change_range(
    [{"path": "fixture/marked.txt", "content": entries[0]["content"], "lines": (3, 3)}], MARKER)
check("outside change range unflagged", ranged["status"] == "clean")
eof = classify_change_range(
    [{"path": "f.txt", "content": MARKER + "\n", "lines": (5, 9)}], MARKER)
check("range beyond EOF unavailable, never clean",
      eof["status"] == "unavailable" and eof["clean"] is False and eof["scanned"] == 0)
padded = classify_change_range(
    [{"path": "f.txt", "content": MARKER}], f"  {MARKER}  ")
check("padded marker normalized and detected", padded["finding_count"] == 1)
for name, bad in (("newline marker invalid", "a\nb"),
                  ("surrogate marker invalid, no crash", "\ud800abc")):
    r = classify_change_range([{"path": "f.txt", "content": "x"}], bad)
    check(name, r["status"] == "invalid_input" and r["clean"] is False)
bad_range = classify_change_range(
    [{"path": "f.txt", "content": MARKER, "lines": "12"}], MARKER)
check("string line range refused typed",
      bad_range["status"] == "unavailable" and bad_range["clean"] is False)
big = classify_change_range(
    [{"path": "f.txt", "content": " ".join(["FAKE1"] * 100000)}], "FAKE1")
check("findings bounded with truncated flag",
      big["finding_count"] == 1000 and big["truncated"] is True)
with tempfile.TemporaryDirectory() as td:
    p = pathlib.Path(td)
    (p / "root").mkdir()
    (p / "root" / "marked.txt").write_text(f"x {MARKER} y\n")
    (p / "root" / "control.txt").write_text("control\n")
    (p / "outside.txt").write_text(MARKER)
    rep2 = scan_local_files(
        ["marked.txt", "control.txt", "absent.txt"], MARKER, root=str(p / "root"))
    check("local files: finding + unavailable, not clean",
          rep2["finding_count"] == 1 and rep2["status"] == "unavailable"
          and MARKER not in json.dumps(rep2))
    escape = scan_local_files(["../outside.txt"], MARKER, root=str(p / "root"))
    check("traversal outside root refused, not read",
          escape["status"] == "unavailable" and escape["finding_count"] == 0)
    absolute = scan_local_files([str(p / "outside.txt")], MARKER, root=str(p / "root"))
    check("absolute path outside root refused, not read",
          absolute["status"] == "unavailable" and absolute["finding_count"] == 0)
passed = sum(1 for _, ok in checks if ok)
print(f"UTP-152 PROBE {passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
