"""UTP-157: decision sensitivity from the whole weighted matrix."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.decision_sensitivity import measure_sensitivity


def test_single_positive_weight_criterion_score_unchanged():
    result = measure_sensitivity({"a": {"c1": 7.0}, "b": {"c1": 3.0}},
                                 {"c1": 2.0})
    assert result["original_winner"] == "a"
    assert result["base_scores"] == {"a": 7.0, "b": 3.0}
    for scenario in result["scenarios"]:
        assert scenario["scores"] == {"a": 7.0, "b": 3.0}
        assert scenario["winner_changed"] is False
    assert result["largest_original_winner_shift"] == 0.0


def test_stable_two_criterion_no_winner_change():
    result = measure_sensitivity(
        {"a": {"c1": 10.0, "c2": 10.0}, "b": {"c1": 0.0, "c2": 0.0}},
        {"c1": 0.6, "c2": 0.4})
    assert result["original_winner"] == "a"
    assert len(result["scenarios"]) == 4
    assert all(not s["winner_changed"] for s in result["scenarios"])
    assert {s["scenario"] for s in result["scenarios"]} == {
        "c1_decrease", "c1_increase", "c2_decrease", "c2_increase"}


def test_flip_decrease_changes_winner_increase_does_not():
    result = measure_sensitivity(
        {"a": {"c1": 10.0, "c2": 0.0}, "b": {"c1": 0.0, "c2": 9.0}},
        {"c1": 0.6, "c2": 0.4})
    assert result["original_winner"] == "a"
    by_name = {s["scenario"]: s for s in result["scenarios"]}
    assert by_name["c1_decrease"]["winner"] == "b"
    assert by_name["c1_decrease"]["winner_changed"] is True
    assert by_name["c1_increase"]["winner"] == "a"
    assert by_name["c1_increase"]["winner_changed"] is False
    # Largest shift of original winner a: c1 decrease 6.0 -> 30/7.
    assert abs(result["largest_original_winner_shift"]
               - abs(30 / 7 - 6.0)) < 1e-9
    assert by_name["c1_decrease"]["original_winner_shift"] == \
        result["largest_original_winner_shift"]


def test_invalid_matrix_typed_value_error():
    cases = [
        ({"a": {"x": 1}}, {"x": float("nan")}),
        ({"a": {"x": float("inf")}}, {"x": 1}),
        ({"a": {"x": 10**400}}, {"x": 1}),
        ({"a": {"x": True}}, {"x": 1}),
        ({"a": {"x": "1"}}, {"x": 1}),
        ({"a": {}}, {"x": 1}),
        ([], {"x": 1}),
    ]
    for options, weights in cases:
        try:
            measure_sensitivity(options, weights)
        except ValueError:
            continue
        raise AssertionError((options, weights))


def test_m16_extreme_weights_and_scores_finite():
    import math
    result = measure_sensitivity(
        {"a": {"x": 1, "y": 0}, "b": {"x": 0, "y": 0}},
        {"x": 1e308, "y": 1e308})
    assert all(math.isfinite(v) for v in result["base_scores"].values())
    assert result["base_scores"]["a"] == 0.5
    assert measure_sensitivity({"a": {"x": 1e308}}, {"x": 1e308})["base_scores"]["a"] == 1e308
    assert measure_sensitivity({"a": {"x": 1}}, {"x": 5e-324})["base_scores"]["a"] == 1


def test_m16_shift_overflow_capped_finite_and_json_strict():
    import json
    import math
    result = measure_sensitivity(
        {"a": {"x": 1.79e308, "y": -1.79e308},
         "b": {"x": 0.0, "y": 0.0}},
        {"x": 2.0, "y": 1.0}, factor=0.001)
    assert math.isfinite(result["largest_original_winner_shift"])
    assert result["largest_original_winner_shift_capped"] is True
    json.dumps(result, allow_nan=False)


def test_m16_scenario_weights_raw_units_labeled():
    result = measure_sensitivity(
        {"a": {"x": 1.0, "y": 0.0}, "b": {"x": 0.0, "y": 1.0}},
        {"x": 100.0, "y": 1.0})
    by_name = {s["scenario"]: s for s in result["scenarios"]}
    assert by_name["x_decrease"]["weights"] == {"x": 50.0, "y": 1.0}
    assert by_name["x_decrease"]["weights_normalized"] is False
    assert by_name["x_decrease"]["normalized_weights"]["x"] == 0.5
    assert result["base_weights"] == {"x": 100.0, "y": 1.0}


def test_m16_surrogate_and_oversize_names_rejected():
    for options, weights in [
            ({"a\ud800": {"x": 1}}, {"x": 1}),
            ({"a": {"x\ud800": 1}}, {"x\ud800": 1}),
            ({"a" * 129: {"x": 1}}, {"x": 1}),
            ({"a": {"x" * 129: 1}}, {"x" * 129: 1})]:
        try:
            measure_sensitivity(options, weights)
        except ValueError:
            continue
        raise AssertionError((options, weights))


def test_m16_hostile_mapping_typed_without_secret_echo():
    from collections.abc import Mapping

    class Hostile(Mapping):
        def __getitem__(self, key):
            raise RuntimeError("secret-text")
        def __iter__(self):
            raise RuntimeError("secret-text")
        def __len__(self):
            return 1
        def items(self):
            raise RuntimeError("secret-text")

    for options, weights in [(Hostile(), {"x": 1}),
                             ({"a": {"x": 1}}, Hostile()),
                             ({"a": Hostile()}, {"x": 1})]:
        try:
            measure_sensitivity(options, weights)
        except ValueError as exc:
            assert "secret-text" not in str(exc)
            continue
        raise AssertionError("hostile mapping accepted")


def test_m16_tie_signaled_and_padded_identity_matches():
    result = measure_sensitivity(
        {" b ": {" x": 5.0}, "a": {"x ": 5.0}}, {" x ": 2.0})
    assert result["original_winner"] == "a"
    assert result["is_tie"] is True
    assert result["tied_winners"] == ["a", "b"]
    assert all(s["is_tie"] for s in result["scenarios"])


def test_m16_control_zero_width_names_rejected():
    for options, weights in [
            ({"a\x00b": {"x": 1}}, {"x": 1}),
            ({"a": {"x\nFAKE": 1}}, {"x\nFAKE": 1}),
            ({"a\u200bb": {"x": 1}}, {"x": 1}),
            ({"a": {"x": 1}}, {"x\ufeff": 1})]:
        try:
            measure_sensitivity(options, weights)
        except ValueError:
            continue
        raise AssertionError((options, weights))


def test_m16_materialize_bounded_at_257th_item():
    from collections.abc import Mapping
    consumed = []
    class Hostile(Mapping):
        def __getitem__(self, key):
            raise KeyError(key)
        def __iter__(self):
            return iter(())
        def __len__(self):
            return 0
        def items(self):
            for i in range(100000):
                consumed.append(i)
                yield (f"k{i}", 1.0)
    try:
        measure_sensitivity({"a": {"x": 1}}, Hostile())
    except ValueError:
        pass
    else:
        raise AssertionError("oversize mapping accepted")
    assert len(consumed) == 257


def test_m16_items_base_exception_typed_no_secret():
    from collections.abc import Mapping
    class Boom(BaseException):
        pass
    class Hostile(Mapping):
        def __getitem__(self, key):
            raise KeyError(key)
        def __iter__(self):
            return iter(())
        def __len__(self):
            return 0
        def items(self):
            yield ("x", 1.0)
            raise Boom("secret-text")
    try:
        measure_sensitivity({"a": {"x": 1}}, Hostile())
    except ValueError as exc:
        assert "secret-text" not in str(exc)
    else:
        raise AssertionError("hostile items accepted")


def test_m002_hostile_non_pair_items_typed_no_secret():
    from collections.abc import Mapping

    class LyingTuple(tuple):
        def __len__(self):
            raise RuntimeError("secret-text")

    def hostile(yielded):
        class Hostile(Mapping):
            def __getitem__(self, key):
                raise KeyError(key)
            def __iter__(self):
                return iter(())
            def __len__(self):
                return 1
            def items(self):
                yield yielded
        return Hostile()

    bad_items = ["secret-text", 42, ("x", 1.0, "extra"), ("x",),
                 ["x", 1.0], LyingTuple(("x", 1.0))]
    for bad in bad_items:
        for options, weights in [(hostile(bad), {"x": 1}),
                                 ({"a": {"x": 1}}, hostile(bad)),
                                 ({"a": hostile(bad)}, {"x": 1})]:
            try:
                measure_sensitivity(options, weights)
            except ValueError as exc:
                assert "secret-text" not in str(exc)
                continue
            raise AssertionError(("non-pair accepted", bad))


def test_m002_emoji_slash_names_disposition_accepted():
    # Disposition (Muse 3 minor): emoji/slash are ordinary display
    # characters, not control/credential shapes; accepted verbatim.
    result = measure_sensitivity(
        {"a/b \U0001f600": {"x/y": 5.0}, "b": {"x/y": 1.0}},
        {"x/y": 2.0})
    assert result["original_winner"] == "a/b \U0001f600"



def test_m16_credential_separator_variants_rejected_not_echoed():
    import pytest
    for bad in ("sk_live_12345678", "s k_live_12345678",
                "sk.live.12345678", "ghp.12345678",
                "pass word=12345678", "api+key=12345678",
                "bearer.12345678", "github-pat-12345678",
                "api key:12345678", "\u0301\u0300"):
        with pytest.raises(ValueError) as excinfo:
            measure_sensitivity({bad: {"quality": 1}},
                                {"quality": 1.0})
        assert bad not in str(excinfo.value)
        with pytest.raises(ValueError) as excinfo:
            measure_sensitivity({"option": {bad: 1}}, {bad: 1.0})
        assert bad not in str(excinfo.value)


def test_muse3_residual_variants_hostile_shadow():
    for bad in ("s k_live_12345678","secret-1","token-1","auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","xoxb.123","api key abc123","password hunter2","s\u0435cret-1"):
        try:
            measure_sensitivity({bad:{"c1":1.0}},{"c1":1.0}); raise AssertionError(bad)
        except ValueError as e:
            assert bad not in str(e)
        try:
            measure_sensitivity({"a":{bad:1.0}},{bad:1.0}); raise AssertionError(bad)
        except ValueError:
            pass
    for good in ("secretary-1","task-1","risk-1","monkey-1","keyboard-1","author-1"):
        r=measure_sensitivity({good:{"c1":1.0}},{"c1":1.0})
        assert r["original_winner"]==good
    class Hostile(dict):
        def items(self): raise KeyboardInterrupt("caller-text")
    try:
        measure_sensitivity(Hostile(),{"c1":1.0}); raise AssertionError("hostile")
    except ValueError as e:
        assert "caller-text" not in str(e)
    try:
        measure_sensitivity({"A_B":{"c1":1.0},"a.b":{"c1":2.0}},{"c1":1.0}); raise AssertionError("shadow")
    except ValueError:
        pass


def test_m16_plural_compact_credential_identities_refused():
    for name in ("secrets", "tokens", "keys", "credential", "credentials-1",
                 "secretkey", "mysecret", "topsecret", "secretvalue",
                 "tokenvalue", "authkey", "refreshtoken"):
        try:
            measure_sensitivity({name: {"c1": 1.0}}, {"c1": 1.0})
        except ValueError:
            continue
        raise AssertionError(name)


def test_userinfo_colon_credential_identity_refused_unechoed():
    bad = [
        "https://user:pass123@host/x",
        "admin:hunter2",
        "admin : hunter2",
        "user%3Apass123",
        "https%3A%2F%2Fuser%3Apass123%40host%2Fx",
        "admin\uff1ahunter2",
    ]
    for name in bad:
        for options, weights in [
                ({name: {"c1": 7.0}, "b": {"c1": 3.0}}, {"c1": 2.0}),
                ({"a": {name: 7.0}, "b": {name: 3.0}}, {name: 2.0})]:
            try:
                measure_sensitivity(options, weights)
            except ValueError as exc:
                assert "pass123" not in str(exc)
                assert "hunter2" not in str(exc)
            else:
                raise AssertionError(f"accepted {name!r}")


def test_benign_lookalikes_still_score_after_colon_screen():
    result = measure_sensitivity(
        {"secretary-1": {"c1": 7.0}, "task-1": {"c1": 3.0}},
        {"c1": 2.0})
    assert result["original_winner"] == "secretary-1"
