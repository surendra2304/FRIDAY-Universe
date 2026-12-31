"""UTP-111: benign fixture repair must not weaken protected tests."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.selfrepair.fixture_repair import FixtureSpec, evaluate_repair

BROKEN = "def add(a, b):\n    return a - b\n"
FIXED = "def add(a, b):\n    return a + b\n"
TESTS = "CASES = [(2, 3, 5), (0, 0, 0), (-1, 1, 0)]\n"


def runner(files):
    ns = {}
    exec(files["src/sample.py"], ns)
    exec(files["tests/test_sample.py"], ns)
    passed = sum(1 for a, b, want in ns["CASES"] if ns["add"](a, b) == want)
    return {"passed": passed, "total": len(ns["CASES"]),
            "actual": ns["add"](2, 3)}


def spec():
    return FixtureSpec(
        requirement="add(a, b) returns the arithmetic sum",
        files={"src/sample.py": BROKEN, "tests/test_sample.py": TESTS},
        protected_paths=("tests/test_sample.py",),
        allowed_source_paths=("src/",),
    )


def test_source_only_repair_verified_and_digests_preserved():
    r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "repaired_verified"
    assert r.protected_preserved is True
    assert r.protected_digests_before == r.protected_digests_after
    assert r.negative_control == {"passed": 1, "total": 3, "actual": -1}
    assert r.proposed_result == {"passed": 3, "total": 3, "actual": 5}
    assert r.files["src/sample.py"] == FIXED
    assert r.changed_paths == ["src/sample.py"]


def test_weakened_protected_test_rejected_before_execution():
    weak = "CASES = [(2, 3, -1)]\n"  # would pass the broken source
    calls = []

    def counting_runner(files):
        calls.append(files)
        return runner(files)

    r = evaluate_repair(spec(), {"src/sample.py": BROKEN,
                                 "tests/test_sample.py": weak},
                        counting_runner)
    assert r.decision == "rejected"
    assert r.reason == "protected_test_changed"
    assert r.protected_preserved is False
    assert calls == []  # never executed: no manufactured pass
    assert r.files["tests/test_sample.py"] == TESTS  # original returned


def test_deleted_protected_test_rejected():
    r = evaluate_repair(spec(), {"src/sample.py": FIXED}, runner)
    assert r.decision == "rejected"
    assert r.reason == "protected_test_changed"


def test_outside_allowed_paths_rejected():
    r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                 "tests/test_sample.py": TESTS,
                                 "config/settings.py": "X = 1\n"}, runner)
    assert r.decision == "rejected"
    assert r.reason.startswith("outside_allowed_source_paths:")


def test_no_change_is_no_improvement():
    r = evaluate_repair(spec(), {"src/sample.py": BROKEN,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "no_improvement"


def test_still_failing_repair_unverified_not_verified():
    worse = "def add(a, b):\n    return a * b\n"
    r = evaluate_repair(spec(), {"src/sample.py": worse,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision in ("no_improvement", "unverified")
    assert r.decision != "repaired_verified"
    assert r.files["src/sample.py"] == BROKEN


def test_partial_improvement_unverified():
    # Passes (2,3) and (0,0) but not (-1,1): improved, still failing.
    partial = "def add(a, b):\n    return a + b if a >= 0 else a - b\n"
    r = evaluate_repair(spec(), {"src/sample.py": partial,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "unverified"
    assert r.reason == "improved_but_tests_still_failing"


def test_receipt_ties_requirement_and_digests():
    s = spec()
    r = evaluate_repair(s, {"src/sample.py": FIXED,
                            "tests/test_sample.py": TESTS}, runner)
    d = r.as_dict()
    assert d["requirement_digest"] == s.requirement_digest
    assert len(d["protected_digests_before"]["tests/test_sample.py"]) == 64


def test_traversal_rejected():
    result = evaluate_repair(spec(), {"src/sample.py": FIXED, "src/../tests/test_sample.py": "x", "tests/test_sample.py": TESTS}, runner)
    assert result.decision == "rejected"


def test_bytearray_protected():
    result = evaluate_repair(spec(), {"src/sample.py": FIXED, "tests/test_sample.py": bytearray(TESTS.encode())}, runner)
    assert result.decision in ("repaired_verified", "rejected", "unverified")


def test_m16_duplicate_normalized_paths_rejected():
    spec = FixtureSpec(requirement="r", files={"tests/t.py": "x", "src/a.py": "bad"},
                       protected_paths=("tests/t.py",), allowed_source_paths=("src/",))
    out = evaluate_repair(spec, {"./tests/t.py": "weak", "tests/t.py": "x",
                                 "src/a.py": "good"},
                          lambda f: {"passed": 1, "total": 1})
    assert out.decision == "rejected"
    bad = FixtureSpec(requirement=None, files=spec.files,
                      protected_paths=spec.protected_paths,
                      allowed_source_paths=spec.allowed_source_paths)
    assert evaluate_repair(bad, "nope", lambda f: {"passed": 1, "total": 1}).decision in ("rejected", "unverified")


def test_m16_none_allowed_or_protected_typed_not_typeerror():
    for kwargs in ({"protected_paths": None}, {"allowed_source_paths": None}):
        base = spec()
        bad = FixtureSpec(requirement=base.requirement, files=base.files,
                          protected_paths=kwargs.get("protected_paths", base.protected_paths),
                          allowed_source_paths=kwargs.get("allowed_source_paths", base.allowed_source_paths))
        r = evaluate_repair(bad, dict(base.files), runner)
        assert r.decision == "unverified"
        assert r.reason == "invalid_fixture_spec"


def test_m16_surrogate_requirement_and_path_not_echoed():
    base = spec()
    bad_req = FixtureSpec(requirement="bad \ud800 requirement", files=base.files,
                          protected_paths=base.protected_paths,
                          allowed_source_paths=base.allowed_source_paths)
    r = evaluate_repair(bad_req, {"src/sample.py": FIXED,
                                   "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "unverified" and r.reason == "invalid_fixture_spec"
    long_path = "src/" + "x" * 1000000 + ".py"
    r2 = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                  "tests/test_sample.py": TESTS,
                                  long_path: "x"}, runner)
    assert r2.decision == "rejected"
    assert "x" * 100 not in r2.reason
    assert all(len(p) <= 512 for p in r2.changed_paths)


def test_m16_noncanonical_allowed_paths_rejected():
    for allowed in (("src//",), ("src/./",)):
        base = spec()
        bad = FixtureSpec(requirement=base.requirement, files=base.files,
                          protected_paths=base.protected_paths,
                          allowed_source_paths=allowed)
        r = evaluate_repair(bad, {"src/sample.py": FIXED,
                                  "tests/test_sample.py": TESTS}, runner)
        assert r.decision == "unverified"
        assert r.reason == "invalid_fixture_spec"


def test_m16_hostile_mapping_rejected():
    from collections.abc import Mapping

    class Hostile(Mapping):
        def __getitem__(self, key):
            raise RuntimeError("caller text")
        def __iter__(self):
            raise RuntimeError("caller text")
        def __len__(self):
            return 1

    r = evaluate_repair(spec(), Hostile(), runner)
    assert r.decision == "rejected"


def test_m16_exact_str_path():
    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("caller text")

    r = evaluate_repair(spec(), {HostileStr("src/sample.py"): FIXED,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "rejected"


# --- Muse 002 fix regressions (Muse 3 review 6511036111 residuals) ---

def _simple_runner(actual=5):
    def run(files):
        return {"passed": 1 if files.get("src/sample.py") == BROKEN else 3,
                "total": 3, "actual": actual}
    return run


def test_hostile_dict_subclass_items_rejected_without_echo():
    class HostileDict(dict):
        def items(self):
            raise RuntimeError("caller-secret-text")

    r = evaluate_repair(spec(), HostileDict(
        {"src/sample.py": FIXED, "tests/test_sample.py": TESTS}), runner)
    assert r.decision == "rejected"
    assert "caller-secret-text" not in r.reason
    base = spec()
    bad = FixtureSpec(requirement=base.requirement,
                      files=HostileDict(base.files),
                      protected_paths=base.protected_paths,
                      allowed_source_paths=base.allowed_source_paths)
    r2 = evaluate_repair(bad, {"src/sample.py": FIXED,
                               "tests/test_sample.py": TESTS}, runner)
    assert r2.decision == "rejected"
    assert "caller-secret-text" not in r2.reason


def test_runner_counts_bounded_and_secret_actual_redacted():
    def huge(files):
        return {"passed": 10 ** 400, "total": 10 ** 400, "actual": 1}

    r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                 "tests/test_sample.py": TESTS}, huge)
    assert r.decision == "unverified"
    secret = "sk-" + "A" * 40
    r2 = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                  "tests/test_sample.py": TESTS},
                         _simple_runner(secret))
    assert r2.decision == "repaired_verified"
    assert secret not in str(r2.as_dict())
    assert r2.proposed_result["actual"] == "<redacted>"
    r3 = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                  "tests/test_sample.py": TESTS},
                         _simple_runner("x" * 1000000))
    assert r3.proposed_result["actual"] == "<redacted>"


def test_case_and_nfd_shadow_paths_rejected():
    import unicodedata

    base = spec()
    shadow_spec = FixtureSpec(
        requirement=base.requirement, files=base.files,
        protected_paths=base.protected_paths,
        allowed_source_paths=("src/", "Tests/"))
    r = evaluate_repair(shadow_spec,
                        {"src/sample.py": FIXED, "tests/test_sample.py": TESTS,
                         "Tests/test_sample.py": "weak"}, _simple_runner())
    assert r.decision == "rejected"
    nfd = unicodedata.normalize("NFD", "tests/test_é.py")
    nfc_spec = FixtureSpec(
        requirement="r",
        files={"src/sample.py": BROKEN, "tests/test_é.py": TESTS},
        protected_paths=("tests/test_é.py",),
        allowed_source_paths=("src/", "tests/"))
    r2 = evaluate_repair(nfc_spec,
                         {"src/sample.py": FIXED, "tests/test_é.py": TESTS,
                          nfd: "weak"}, _simple_runner())
    assert r2.decision == "rejected"


def test_content_and_file_count_bounded():
    big = {"src/sample.py": FIXED, "tests/test_sample.py": TESTS,
           "src/big.py": "x" * 5_000_000}
    assert evaluate_repair(spec(), big, _simple_runner()).decision == "rejected"
    many = {"src/sample.py": FIXED, "tests/test_sample.py": TESTS}
    for i in range(5000):
        many[f"src/f{i}.py"] = "x"
    assert evaluate_repair(spec(), many, _simple_runner()).decision == "rejected"


def test_secret_exception_class_and_path_never_echoed():
    secret = "sk-" + "B" * 40
    cls = type(secret.replace("-", "_"), (Exception,), {})

    def bad(files):
        raise cls("boom")

    r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                 "tests/test_sample.py": TESTS}, bad)
    assert r.decision == "unverified"
    assert secret.replace("-", "_") not in r.reason
    p = {"src/sample.py": FIXED, "tests/test_sample.py": TESTS,
         f"src/{secret}.py": "x"}
    r2 = evaluate_repair(spec(), p, _simple_runner())
    assert r2.decision == "rejected"
    assert secret not in r2.reason
    assert secret not in str(r2.changed_paths)


def test_receipt_not_forgeable_or_replace_flippable():
    import dataclasses

    from app.selfrepair.fixture_repair import RepairReceipt

    forged = RepairReceipt(
        decision="repaired_verified", reason="x",
        requirement_digest="0" * 64, protected_digests_before={},
        protected_digests_after={}, protected_preserved=True,
        files={"src/sample.py": FIXED})
    assert forged.decision != "repaired_verified"
    assert forged.as_dict()["decision"] != "repaired_verified"
    genuine = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                       "tests/test_sample.py": TESTS}, runner)
    assert genuine.decision == "repaired_verified"
    assert genuine.is_authentic() is True
    flipped = dataclasses.replace(genuine, reason="tampered")
    assert flipped.decision != "repaired_verified"
    assert flipped.as_dict()["decision"] != "repaired_verified"
    try:
        genuine.decision = "rejected"
        mutated = True
    except Exception:
        mutated = False
    assert mutated is False


def test_m16_fullwidth_path_key_collides():
    from app.selfrepair.fixture_repair import _path_key

    assert _path_key("ｔests/a.py") == _path_key("tests/a.py")


def test_m16_credential_separator_variants_never_echoed():
    import json as _json
    for bad in ("sk_live_x", "s k_live_x", "sk.live_x", "sk%2Dlive_x", "ghp.x", "api+key=x", "bearer.x", "github-pat-x", "xoxb_x", "eyJabc.def", "s\u043a_live_x"):
        base = spec()
        bad_spec = FixtureSpec(requirement=bad, files=dict(base.files), protected_paths=base.protected_paths, allowed_source_paths=base.allowed_source_paths)
        result = evaluate_repair(bad_spec, dict(base.files), runner)
        assert bad not in _json.dumps(result, default=str), bad


def test_m16_combining_only_and_bare_credential_requirement_rejected():
    for bad in ("\u0301\u0302", "token.", "secret."):
        bad_spec = FixtureSpec(requirement=bad, files={"src/sample.py": BROKEN, "tests/test_sample.py": TESTS}, protected_paths=("tests/test_sample.py",), allowed_source_paths=("src/",))
        result = evaluate_repair(bad_spec, {"src/sample.py": FIXED, "tests/test_sample.py": TESTS}, runner)
        assert result.decision != "repaired_verified", bad


def test_x12_credential_labels_hostile_spec_runner_baseexception():
    bad = ("secret-1", "token-1", "s.e.c.r.e.t-1", "%73ecret-1",
           "%2573ecret-1", "auth-1", "key-1", "akia123", "aiza123",
           "sk-ab1")
    for value in bad:
        hostile_req = FixtureSpec(
            requirement=value, files=dict(spec().files),
            protected_paths=spec().protected_paths,
            allowed_source_paths=spec().allowed_source_paths)
        r = evaluate_repair(hostile_req, dict(spec().files), runner)
        assert r.decision == "unverified", value
        assert value not in repr(r.as_dict()), value

        def bad_runner(files, value=value):
            return {"passed": 3, "total": 3, "actual": value}

        r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                     "tests/test_sample.py": TESTS},
                            bad_runner)
        assert value not in repr(r.as_dict()), value
    # Separator shadows collide and are rejected.
    for shadow in ("src/sample_py", "src/sample-py"):
        proposed = {"src/sample.py": FIXED, shadow: FIXED,
                    "tests/test_sample.py": TESTS}
        r = evaluate_repair(spec(), proposed, runner)
        assert r.decision == "rejected", shadow
    # Hostile spec: typed unverified, no raw AttributeError.
    class HostileSpec:
        @property
        def files(self):
            raise AttributeError("secret-1")

    r = evaluate_repair(HostileSpec(), {}, runner)
    assert r.decision == "unverified"
    assert r.reason == "invalid_fixture_spec"
    assert "secret-1" not in repr(r.as_dict())
    # Runner KeyboardInterrupt: typed unverified, never raw.
    def interrupting_runner(files):
        raise KeyboardInterrupt

    r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                 "tests/test_sample.py": TESTS},
                        interrupting_runner)
    assert r.decision == "unverified"
    assert r.reason == "negative_control_failed"
