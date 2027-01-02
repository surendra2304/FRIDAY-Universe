"""UTP-019: accuracy separate from successful scoring jobs."""

import math

from futuris.upgrade.forecast_accuracy import score_holdout

RECORDS = [
    {"forecast_id": "a", "horizon": "1d", "probability": 0.8,
     "reference_probability": 0.5, "outcome": 1},
    {"forecast_id": "b", "horizon": "1d", "probability": 0.2,
     "reference_probability": 0.5, "outcome": 0},
    {"forecast_id": "c", "horizon": "7d", "probability": 0.9,
     "reference_probability": 0.5, "outcome": 0},
    {"forecast_id": "d", "horizon": "1d", "probability": 0.7,
     "reference_probability": 0.5, "outcome": None},
]


def test_brier_delta_coverage_and_worse_than_baseline():
    report = score_holdout(RECORDS)
    assert report["status"] == "measured"
    assert report["sample_count"] == 3
    assert report["unresolved_count"] == 1
    assert report["coverage"] == 0.75
    one = report["horizons"]["1d"]
    assert one["sample_count"] == 2
    assert abs(one["brier_score"] - 0.04) < 1e-12
    assert abs(one["reference_brier_score"] - 0.25) < 1e-12
    assert abs(one["delta_to_baseline"] - 0.21) < 1e-12
    # Delta > 0 but only 2 outcomes: below the minimum sample, so
    # no skill is claimed on so little evidence.
    assert one["skill_claimed"] is False
    seven = report["horizons"]["7d"]
    assert abs(seven["brier_score"] - 0.81) < 1e-12
    assert seven["delta_to_baseline"] < 0
    assert seven["skill_claimed"] is False
    assert report["skill_claimed"] is False


def test_replay_identical_and_no_outcomes_insufficient():
    assert score_holdout(RECORDS) == score_holdout(RECORDS)
    unresolved = [dict(r, outcome=None) for r in RECORDS]
    report = score_holdout(unresolved)
    assert report["status"] == "insufficient_evidence"
    assert report["sample_count"] == 0
    assert report["coverage"] == 0.0
    assert report["skill_claimed"] is False
    assert report["horizons"] == {}


def test_invalid_and_conflicting_duplicate_never_scored():
    bad = [
        {"forecast_id": "nan", "horizon": "1d",
         "probability": math.nan, "reference_probability": 0.5,
         "outcome": 1},
        {"forecast_id": "bool", "horizon": "1d", "probability": True,
         "reference_probability": 0.5, "outcome": 1},
        {"forecast_id": "huge", "horizon": "1d",
         "probability": 10 ** 400, "reference_probability": 0.5,
         "outcome": 1},
        {"forecast_id": "str", "horizon": "1d", "probability": "0.5",
         "reference_probability": 0.5, "outcome": 1},
        "not-a-record",
    ]
    report = score_holdout(bad)
    assert report["status"] == "insufficient_evidence"
    assert report["invalid_count"] == len(bad)
    conflict = score_holdout(RECORDS + [dict(RECORDS[0], outcome=0)])
    assert conflict["status"] == "invalid_duplicate"
    assert conflict["skill_claimed"] is False


def test_padded_identity_and_horizon_normalized():
    padded = [dict(RECORDS[0], forecast_id=" a ", horizon=" 1d ")]
    # Same normalized ID with a conflicting outcome invalidates,
    # instead of double-counting as a distinct forecast.
    conflict = score_holdout(RECORDS + padded[:0] + [
        dict(RECORDS[0], forecast_id=" a ", outcome=0)])
    assert conflict["status"] == "invalid_duplicate"
    assert conflict["forecast_id"] == "a"
    # Padded horizon groups with the unpadded horizon.
    report = score_holdout(padded + [RECORDS[1]])
    assert list(report["horizons"]) == ["1d"]
    assert report["horizons"]["1d"]["sample_count"] == 2
    # Identical padded duplicate is a duplicate, not a new sample.
    dup = score_holdout([RECORDS[0], dict(RECORDS[0],
                                          forecast_id=" a ")])
    assert dup["duplicate_count"] == 1
    assert dup["sample_count"] == 1


def test_single_outcome_never_claims_skill():
    one = score_holdout([RECORDS[0]])
    horizon = one["horizons"]["1d"]
    assert horizon["sample_count"] == 1
    assert horizon["delta_to_baseline"] > 0
    assert horizon["skill_claimed"] is False
    assert one["skill_claimed"] is False
    enough = [dict(RECORDS[0], forecast_id=f"f{i}")
              for i in range(horizon["skill_sample_minimum"])]
    report = score_holdout(enough)
    assert report["horizons"]["1d"]["skill_claimed"] is True
    assert report["skill_claimed"] is True

def test_blank_or_typed_holdout_version_never_measured():
    enough = [dict(RECORDS[0], forecast_id=f"f{i}") for i in range(5)]
    for bad_version in ("", "   ", None, 123, True):
        report = score_holdout(enough, holdout_version=bad_version)
        assert report["status"] == "invalid_holdout_version"
        assert report["holdout_version"] is None
        assert report["skill_claimed"] is False
        assert report["horizons"] == {}
    padded = score_holdout(enough, holdout_version=" fixture-v2 ")
    assert padded["status"] == "measured"
    assert padded["holdout_version"] == "fixture-v2"


def test_m16_bool_outcome():
    from futuris.upgrade.forecast_accuracy import score_holdout
    assert score_holdout([{"forecast_id":"a","horizon":"h","probability":0.5,"reference_probability":0.5,"outcome":True}])["invalid_count"]==1


def test_surrogate_unbounded_and_secret_identities_never_echoed():
    base = RECORDS[0]
    bad_version = score_holdout(
        [base], holdout_version="\ud800fixture")
    assert bad_version["status"] == "invalid_holdout_version"
    assert bad_version["holdout_version"] is None
    for field, value in (
            ("forecast_id", "\ud800"),
            ("forecast_id", "x" * 1_000_000),
            ("forecast_id", "sk-" + "a" * 32),
            ("horizon", "\ud801"),
            ("horizon", "h" * 1_000_000)):
        report = score_holdout([dict(base, **{field: value})])
        assert report["status"] == "insufficient_evidence"
        assert report["invalid_count"] == 1
        assert report["horizons"] == {}
        assert value not in repr(report)


def test_hostile_inputs_return_typed_results_never_raw():
    class BadMapping(dict):
        def get(self, key, default=None):
            raise RuntimeError("caller-secret-text")

    class BadStr(str):
        def strip(self, *args):
            raise RuntimeError("caller-secret-text")

    def hostile_iterator():
        yield RECORDS[0]
        raise RuntimeError("caller-secret-text")

    report = score_holdout([BadMapping(RECORDS[0])])
    assert report["status"] == "insufficient_evidence"
    assert report["invalid_count"] == 1
    assert "caller-secret-text" not in repr(report)

    report = score_holdout(hostile_iterator())
    assert report["status"] == "invalid_records"
    assert report["skill_claimed"] is False
    assert "caller-secret-text" not in repr(report)

    report = score_holdout(
        [dict(RECORDS[0], forecast_id=BadStr("a"))],
        holdout_version=BadStr("fixture-v1"))
    assert report["status"] == "invalid_holdout_version"
    assert "caller-secret-text" not in repr(report)


def test_unresolved_superseded_by_identical_resolved_record():
    unresolved = dict(RECORDS[0], outcome=None)
    report = score_holdout([unresolved, RECORDS[0]])
    assert report["status"] == "measured"
    assert report["sample_count"] == 1
    assert report["unresolved_count"] == 0
    assert report["superseded_count"] == 1
    assert report["coverage"] == 1.0
    # Stale unresolved replay after resolution changes nothing.
    replay = score_holdout([RECORDS[0], unresolved])
    assert replay["status"] == "measured"
    assert replay["sample_count"] == 1
    assert replay["duplicate_count"] == 1
    # A changed forecast is still a conflicting duplicate.
    conflict = score_holdout(
        [unresolved, dict(RECORDS[0], probability=0.7)])
    assert conflict["status"] == "invalid_duplicate"


def test_float_outcome_never_measured():
    for outcome in (0.0, 1.0):
        report = score_holdout([dict(RECORDS[0], outcome=outcome)])
        assert report["status"] == "insufficient_evidence"
        assert report["invalid_count"] == 1
        assert report["sample_count"] == 0


def test_m16_credential_separator_variants_never_echoed():
    import json as _json
    for bad in ("sk_live_x", "s k_live_x", "sk.live_x", "sk%2Dlive_x", "ghp.x", "api+key=x", "bearer.x", "github-pat-x", "xoxb_x", "eyJabc.def", "s\u043a_live_x", "\u0301\u0302"):
        result = score_holdout([], holdout_version=bad)
        assert result["holdout_version"] is None, bad
        assert bad not in _json.dumps(result), bad


def test_m16_bare_credential_names_refused_never_echoed():
    import json as _json
    for bad in ("token", "key", "auth", "pwd"):
        result = score_holdout([], holdout_version=bad)
        assert result["status"] == "invalid_holdout_version", bad
        assert bad not in _json.dumps(result), bad


def test_m16_shadow_forecast_ids_do_not_both_score():
    rows = [
        {"forecast_id": "Case-Id", "horizon": "1d", "probability": 0.8, "reference_probability": 0.5, "outcome": 1},
        {"forecast_id": "case-id", "horizon": "1d", "probability": 0.2, "reference_probability": 0.5, "outcome": 0},
    ]
    result = score_holdout(rows)
    assert result["status"] == "invalid_duplicate"
    assert result["sample_count"] == 0


def test_m16_hostile_base_exception_iterator_propagates():
    # Narrow hostile handling (TP13 8304780375): KeyboardInterrupt
    # propagates, never swallowed into a typed report.
    class Hostile:
        def __iter__(self):
            return self
        def __next__(self):
            raise KeyboardInterrupt("raw-secret")
    try:
        score_holdout(Hostile())
    except KeyboardInterrupt:
        pass
    else:
        raise AssertionError("KeyboardInterrupt must propagate")


def test_muse3_residual_variants_benign_and_shadow():
    import json as _json
    base={"forecast_id":"a","horizon":"1d","probability":0.8,"reference_probability":0.5,"outcome":1}
    for bad in ("secret-1","s.e.c.r.e.t-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","s\u0435cret-1","\uff53ecret-1"):
        out=score_holdout([dict(base,forecast_id=bad)])
        assert out["invalid_count"]==1 and out["sample_count"]==0,bad
        assert bad not in _json.dumps(out),bad
        out=score_holdout([base],holdout_version=bad)
        assert out["status"]=="invalid_holdout_version" and out["holdout_version"] is None,bad
    for good in ("monkey-1","keyboard-1","author-1","secretary-1","task-1","risk-1"):
        out=score_holdout([dict(base,forecast_id=good)],holdout_version=good)
        assert out["status"]=="measured" and out["sample_count"]==1,good
    rows=[dict(base,forecast_id="a-b",horizon="7D"),dict(base,forecast_id="a_b",horizon="7d"),dict(base,forecast_id="a.b",horizon="7d"),dict(base,forecast_id="A-B",horizon="7D")]
    out=score_holdout(rows)
    assert out["sample_count"]==1 and out["duplicate_count"]==3
    assert list(out["horizons"])==["7d"]


def test_m16_embedded_credential_variants_refused():
    for name in ("privatekey-1", "credentials-1", "secrets", "tokens",
                 "mysecret", "topsecret", "secretvalue", "authkey",
                 "passkey", "masterkey", "sshkey", "gpgkey", "licensekey"):
        report = score_holdout(RECORDS, holdout_version=name)
        assert report["status"] == "invalid_holdout_version"
        assert name not in str(report)


def test_m16_plural_compound_credential_ids_refused():
    for name in ("keys-1", "auths-1", "signingkey-1"):
        records = [{**RECORDS[0], "forecast_id": name}] + RECORDS[1:]
        report = score_holdout(records)
        assert name not in str(report)


def test_m16_compact_key_holdout_version_refused():
    for bad in ("productkey", "encryptionkey"):
        report = score_holdout(RECORDS, holdout_version=bad)
        assert report["status"] == "invalid_holdout_version", bad
        assert report["holdout_version"] is None
        assert bad not in str(report)


def test_x3_residual_cohort_horizon_records():
    import json as _json
    base = RECORDS[0]
    for bad in ("session-1", "cookie-1", "jwt-1", "vault-1", "keystore",
                "mfa-1", "s3cret-1", "p455word-1", "t0ken-1",
                "admin:hunter2", "https://user:pass123@host/x",
                "sessions-1", "sessionvalue", "mycookie"):
        out = score_holdout([dict(base, forecast_id=bad)])
        assert out["invalid_count"] == 1 and out["sample_count"] == 0, bad
        assert bad not in _json.dumps(out), bad
        out = score_holdout([base], holdout_version=bad)
        assert out["status"] == "invalid_holdout_version", bad
    for good in ("monkey-1", "keyboard-1", "author-1", "secretary-1",
                 "task-1", "risk-1", "tokenizer-1"):
        out = score_holdout([dict(base, forecast_id=good)],
                            holdout_version=good)
        assert out["status"] == "measured", good
    rows = [dict(base, forecast_id="a", horizon="7D"),
            dict(base, forecast_id="b", horizon="7 d"),
            dict(base, forecast_id="c", horizon="7-d")]
    out = score_holdout(rows)
    assert list(out["horizons"]) == ["7d"]
    assert out["horizons"]["7d"]["sample_count"] == 3
    # Version echoed exact (stripped), not normalized.
    out = score_holdout([base], holdout_version=" Fixture V2 ")
    assert out["holdout_version"] == "Fixture V2"
    for bad_records in (None, "abc", b"abc", {"forecast_id": "a"}):
        out = score_holdout(bad_records)
        assert out["status"] == "invalid_records", bad_records
        assert out["invalid_count"] == 1


def test_tp13_affixed_shadow_hostile_residual():
    import json as _json
    base = RECORDS[0]
    markers = ("session", "cookie", "private", "recovery", "signing",
               "master", "mnemonic", "seedphrase", "passkey", "jwt",
               "vault", "keystore", "auth", "token", "secret",
               "credential")
    bad = [f"my{m}-1" for m in markers] + [f"x{m}y-1" for m in markers]
    bad += ["totp-1", "2fa-1", "xsessiony-1"]
    for name in bad:
        out = score_holdout([dict(base, forecast_id=name)])
        assert out["invalid_count"] == 1 and out["sample_count"] == 0, name
        assert name not in _json.dumps(out), name
        out = score_holdout([base], holdout_version=name)
        assert out["status"] == "invalid_holdout_version", name
        assert out["holdout_version"] is None, name
        assert name not in _json.dumps(out), name
    for good in ("monkey-1", "keyboard-1", "author-1", "secretary-1",
                 "task-1", "risk-1", "tokenizer-1"):
        out = score_holdout([dict(base, forecast_id=good)],
                            holdout_version=good)
        assert out["status"] == "measured", good
    # Compact vs separated shadow is one identity, never both scored.
    rows = [dict(base, forecast_id="ab1"), dict(base, forecast_id="a-b1"),
            dict(base, forecast_id="a_b1"), dict(base, forecast_id="a.b1")]
    out = score_holdout(rows)
    assert out["sample_count"] == 1 and out["duplicate_count"] == 3
    # Hostile mapping/iter() KeyboardInterrupt propagates.
    class HostileMap(dict):
        def get(self, *args):
            raise KeyboardInterrupt("raw-secret")
    class HostileIter:
        def __iter__(self):
            raise KeyboardInterrupt("raw-secret")
    for hostile in ([HostileMap()], HostileIter()):
        try:
            score_holdout(hostile)
        except KeyboardInterrupt:
            pass
        else:
            raise AssertionError("KeyboardInterrupt must propagate")


def test_tp1_synonym_cohort_and_mastermind_residual():
    import json as _json
    base = RECORDS[0]
    bad = ("accesskey-1", "hmac-1", "salt-1", "nonce-1", "sso-1",
           "cert-1", "certificate-1", "login-1", "username-1",
           "pass-1", "cipher-1", "encryption-1", "kerberos-1",
           "saml-1", "gpg-1")
    for name in bad:
        out = score_holdout([dict(base, forecast_id=name)])
        assert out["invalid_count"] == 1 and out["sample_count"] == 0, name
        assert name not in _json.dumps(out), name
        out = score_holdout([base], holdout_version=name)
        assert out["status"] == "invalid_holdout_version", name
        assert out["holdout_version"] is None, name
        assert name not in _json.dumps(out), name
        out = score_holdout([dict(base, horizon=name)])
        assert out["invalid_count"] == 1, name
        assert name not in _json.dumps(out), name
    for good in ("mastermind-1", "secretary-1", "tokenizer-1",
                 "monkey-1", "keyboard-1", "author-1", "task-1",
                 "risk-1", "passport-1", "forecast-1"):
        out = score_holdout([dict(base, forecast_id=good)],
                            holdout_version=good)
        assert out["status"] == "measured", good
