"""UTP-275: malformed decision scores refused pre-mutation."""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from cortex.decision.score_guard import DecisionMatrix


def _matrix():
    matrix = DecisionMatrix(choices=["fixture-a", "fixture-b"],
                            criteria=["quality"])
    matrix.set_score(choice="fixture-a", criterion="quality", value=8)
    matrix.set_score(choice="fixture-b", criterion="quality", value=5)
    return matrix


def test_finite_matrix_recommends_expected():
    result = _matrix().recommend()
    assert result["status"] == "recommended"
    assert result["choice"] == "fixture-a"


def test_malformed_refused_good_value_unchanged():
    matrix = _matrix()
    for bad in ("8", True, None, [8]):
        result = matrix.set_score(choice="fixture-a",
                                  criterion="quality", value=bad)
        assert result["accepted"] is False
        assert result["reason"] == "malformed_score"
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_non_finite_and_unknown_refused():
    matrix = _matrix()
    for bad in (math.inf, -math.inf, math.nan):
        result = matrix.set_score(choice="fixture-a",
                                  criterion="quality", value=bad)
        assert result["reason"] == "non_finite_score"
    unknown = matrix.set_score(choice="fixture-a",
                               criterion="nope", value=1)
    assert unknown["reason"] == "unknown_criterion"
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_missing_cell_remains_missing():
    matrix = DecisionMatrix(choices=["fixture-a", "fixture-b"],
                            criteria=["quality"])
    matrix.set_score(choice="fixture-a", criterion="quality", value=8)
    result = matrix.recommend()
    assert result["status"] == "incomplete"
    assert result["missing"] == [("fixture-b", "quality")]
    assert matrix.get_score("fixture-b", "quality") is None


def test_huge_int_refused_not_raised():
    matrix = _matrix()
    result = matrix.set_score(choice="fixture-a",
                              criterion="quality", value=10 ** 400)
    assert result["accepted"] is False
    assert result["reason"] == "non_finite_score"
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_large_finite_scores_total_overflow_refused():
    matrix = DecisionMatrix(choices=["a"], criteria=["x", "y"])
    matrix.set_score(choice="a", criterion="x", value=1e308)
    matrix.set_score(choice="a", criterion="y", value=1e308)
    out = matrix.recommend()
    assert out["status"] == "incomplete"
    assert out["choice"] is None
    assert out["reason"] == "non_finite_total"



def test_m16_nan_score():
    from cortex.decision.score_guard import DecisionMatrix
    m=DecisionMatrix(choices=["a"],criteria=["k"])
    assert m.set_score(choice="a",criterion="k",value=float("nan"))["accepted"] is False


def test_m16_blank_choice_and_bare_string_rejected():
    import pytest
    for kwargs in ({"choices": "ab", "criteria": ["k"]},
                   {"choices": [" "], "criteria": ["k"]},
                   {"choices": ["a"], "criteria": "k"}):
        with pytest.raises(ValueError):
            DecisionMatrix(**kwargs)
    matrix = DecisionMatrix(choices=[" a "], criteria=[" k "])
    assert matrix.set_score(choice="a", criterion="k", value=1)["accepted"]


def test_surrogate_and_oversized_identity_refused_not_echoed():
    import pytest
    for bad in ("bad\ud800", "x" * 1_000_000, "sk-secretvalue123"):
        with pytest.raises(ValueError) as excinfo:
            DecisionMatrix(choices=[bad], criteria=["k"])
        assert bad[:20] not in str(excinfo.value)
    matrix = _matrix()
    result = matrix.set_score(choice="bad\ud800", criterion="quality",
                              value=1)
    assert result == {"accepted": False, "reason": "unknown_choice"}
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_hostile_iterable_and_dict_collection_refused_typed():
    import pytest

    class HostileIter:
        def __iter__(self):
            raise RuntimeError("secret-caller-text")

    for bad in (HostileIter(), {"fixture-a": 1}):
        with pytest.raises(ValueError) as excinfo:
            DecisionMatrix(choices=bad, criteria=["k"])
        assert "secret-caller-text" not in str(excinfo.value)


def test_hostile_str_subclass_never_invoked():
    import pytest

    class HostileStr(str):
        def strip(self):
            raise RuntimeError("secret-caller-text")

    with pytest.raises(ValueError):
        DecisionMatrix(choices=[HostileStr("a")], criteria=["k"])
    matrix = _matrix()
    result = matrix.set_score(choice=HostileStr("fixture-a"),
                              criterion="quality", value=1)
    assert result["reason"] == "unknown_choice"
    assert matrix.get_score(HostileStr("fixture-a"), "quality") is None
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_hostile_numeric_subclass_refused_typed():
    class HostileFloat(float):
        def __float__(self):
            raise RuntimeError("secret-caller-text")

    matrix = _matrix()
    result = matrix.set_score(choice="fixture-a", criterion="quality",
                              value=HostileFloat(1.5))
    assert result == {"accepted": False, "reason": "malformed_score"}
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_unhashable_and_nonstring_get_score_returns_none():
    matrix = _matrix()
    assert matrix.get_score(["fixture-a"], "quality") is None
    assert matrix.get_score("fixture-a", {"quality": 1}) is None
    assert matrix.get_score(None, None) is None
    assert matrix.get_score(" fixture-a ", " quality ") == 8.0


def test_oversized_collection_refused():
    import pytest
    with pytest.raises(ValueError):
        DecisionMatrix(choices=[f"c{i}" for i in range(1001)],
                       criteria=["k"])



def test_m16_credential_separator_variants_refused_not_echoed():
    import pytest
    for bad in ("sk_live_12345678", "s k_live_12345678",
                "sk.live.12345678", "ghp.12345678",
                "pass word=12345678", "api+key=12345678",
                "bearer.12345678", "github-pat-12345678",
                "api key:12345678", "\u0301\u0300"):
        with pytest.raises(ValueError) as excinfo:
            DecisionMatrix(choices=[bad], criteria=["cost"])
        assert bad not in str(excinfo.value)


def test_muse3_residual_variants_hostile_bounded_shadow_private():
    for bad in ("s k_live_12345678","secret-1","token-1","auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","xoxb.123","api key abc123","password hunter2","s\u0435cret-1"):
        try:
            DecisionMatrix(choices=[bad],criteria=["quality"]); raise AssertionError(bad)
        except ValueError as e:
            assert bad not in str(e)
    for good in ("secretary-1","task-1","risk-1"):
        assert DecisionMatrix(choices=[good],criteria=["quality"]).choices==[good]
    def hostile():
        yield "a"
        raise KeyboardInterrupt("caller-text")
    try:
        DecisionMatrix(choices=hostile(),criteria=["quality"]); raise AssertionError("hostile")
    except KeyboardInterrupt:
        pass  # TP7: interrupt propagates, never swallowed typed
    consumed=[]
    def big():
        for i in range(100000):
            consumed.append(i); yield f"c{i}"
    try:
        DecisionMatrix(choices=big(),criteria=["quality"]); raise AssertionError("big")
    except ValueError:
        pass
    assert len(consumed)<=1001
    m=DecisionMatrix(choices=["A_B","a.b"],criteria=["quality"])
    assert m.choices==["a-b"]
    m.choices.append("evil"); m.cells[("evil","quality")]=99
    assert m.choices==["a-b"] and m.cells=={}
    try:
        m.choices=["evil"]; raise AssertionError("forge")
    except AttributeError:
        pass


def test_m16_plural_compact_credential_choice_refused():
    import pytest
    for name in ("secrets-1", "tokens-1", "keys-1", "auths-1", "credentials-1", "secretkey-1", "refreshtoken-1"):
        with pytest.raises((ValueError, TypeError)):
            DecisionMatrix(choices=[name], criteria=["quality"])


def test_tp7_synonym_leet_colon_identities_refused_not_echoed():
    import pytest
    bad = ("session-1", "cookie-1", "private-1", "recovery-1",
           "signing-1", "master-1", "sessions-1", "cookies-1",
           "s3ss10n-1", "c00k13-1", "pr1v4t3-1", "r3c0v3ry-1",
           "51gn1ng-1", "m45t3r-1", "sessionid-1", "masterkey-1",
           "secretvalue", "thesecret", "admin:hunter2",
           "https://user:pass123@host/x", "%73ession-1",
           "session=abc123")
    for name in bad:
        with pytest.raises(ValueError) as excinfo:
            DecisionMatrix(choices=[name], criteria=["quality"])
        assert name not in str(excinfo.value)
        with pytest.raises(ValueError):
            DecisionMatrix(choices=["fixture-a"], criteria=[name])
    for good in ("secretary-1", "tokenizer-1", "monkey-1",
                 "keyboard-1", "author-1", "task-1", "risk-1",
                 "passport-1", "mastermind-1", "cookbook-1"):
        assert DecisionMatrix(choices=[good],
                              criteria=["quality"]).choices == [good]


def test_tp7_keyboard_interrupt_propagates_not_typed():
    import pytest

    def hostile():
        yield "a"
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        DecisionMatrix(choices=hostile(), criteria=["quality"])


def test_tp7_x3_residual_cohort_colon_assignment_shadow():
    import pytest
    for name in ("keystore-1", "mfa-1", "2fa-1", "webauthn-1",
                 "keycard-1", "accesscard-1", "certificate-1",
                 "login-1", "foo:bar", "keystore=abc", "mfa=123456"):
        with pytest.raises(ValueError) as excinfo:
            DecisionMatrix(choices=[name], criteria=["quality"])
        assert name not in str(excinfo.value)
        with pytest.raises(ValueError):
            DecisionMatrix(choices=["fixture-a"], criteria=[name])
    for good in ("secretary-notes", "tokenizer-1", "monkey",
                 "keyboard", "author", "task-1", "risk-1",
                 "disk-1", "passport", "mastermind"):
        assert DecisionMatrix(choices=[good],
                              criteria=["quality"]).choices == [good]
    # Accent shadows canonicalise to one identity.
    for variant in ("café", "cafè", "cafe", "CAFÉ"):
        assert DecisionMatrix(choices=[variant],
                              criteria=["quality"]).choices == ["cafe"]
