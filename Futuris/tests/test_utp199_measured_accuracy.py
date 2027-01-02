"""UTP-199: only source-bound independently measured outcomes score."""

from futuris.upgrade.measured_accuracy import census

SOURCES = ["obs-2026-01"]
ROWS = [
    {"id": "f1", "provenance": "verified_observed", "correct": True,
     "source_id": "obs-2026-01"},
    {"id": "f2", "provenance": "self_assessed", "correct": True},
    {"id": "f3", "provenance": "missing", "correct": None},
    {"id": "f4", "provenance": "unsourced", "correct": True},
]


def test_only_measured_contributes_and_replay_stable():
    result = census(ROWS, SOURCES)
    assert result["measured_accuracy"] == 1.0
    assert result["measured_count"] == 1
    assert {e["id"] for e in result["excluded"]} == {"f2", "f3", "f4"}
    assert all(e["score"] is None and e["reason"]
               for e in result["excluded"])
    replay = census(ROWS + ROWS[:1], SOURCES)
    assert replay["measured_accuracy"] == 1.0
    assert replay["duplicate_count"] == 1


def test_zero_measured_is_insufficient_not_good():
    result = census(ROWS[1:], SOURCES)
    assert result["status"] == "insufficient_data"
    assert result["measured_accuracy"] is None


def test_m16_padded_provenance():
    r = census([{"id": " a ", "provenance": " verified_observed ",
                 "correct": False, "source_id": " obs-2026-01 "}], SOURCES)
    assert r["measured_count"] == 1 and r["measured_accuracy"] == 0


def test_m16_unhashable_provenance_excluded():
    out = census([{"id": "a", "provenance": [], "correct": True},
                  ROWS[0]], SOURCES)
    assert out["measured_count"] == 1
    assert out["invalid_count"] == 1
    assert out["excluded"][0]["reason"] == "invalid_provenance"


def test_forged_verified_label_without_source_not_measured():
    out = census([{"id": "x", "provenance": "verified_observed",
                   "correct": True}])
    assert out["status"] == "insufficient_data"
    assert out["excluded"][0]["reason"] == \
        "verified_observed_without_trusted_source"
    out = census([{"id": "x", "provenance": "verified_observed",
                   "correct": True, "source_id": "made-up"}], SOURCES)
    assert out["measured_count"] == 0


def test_malformed_rows_visible_not_silently_dropped():
    out = census([{"id": " ", "provenance": "self_assessed"}, 123,
                  {"id": 1, "provenance": "self_assessed"},
                  {"id": True, "provenance": "self_assessed"},
                  {"id": "ok", "provenance": "self_assessed",
                   "correct": True, "extra": 1}], SOURCES)
    assert out["invalid_count"] == 5
    assert len(out["excluded"]) == 5
    assert out["measured_count"] == 0


def test_rows_container_typed():
    for bad in ("junk", {"a": 1}, None, 123):
        out = census(bad, SOURCES)
        assert out["status"] == "invalid_input"
        assert out["measured_accuracy"] is None
    assert census([], SOURCES)["status"] == "insufficient_data"
    assert census(ROWS, "obs-2026-01")["status"] == "invalid_input"


def test_correct_must_be_exact_bool_for_measured():
    rows = [{"id": str(i), "provenance": "verified_observed",
             "correct": v, "source_id": "obs-2026-01"}
            for i, v in enumerate([1, "true", None])]
    rows.append({"id": "m", "provenance": "verified_observed",
                 "source_id": "obs-2026-01"})
    out = census(rows, SOURCES)
    assert out["measured_count"] == 0
    assert {e["reason"] for e in out["excluded"]} == {"invalid_correct"}


def test_conflicting_padded_duplicate_signalled_and_unscored():
    out = census([{"id": " a ", "provenance": "self_assessed",
                   "correct": True},
                  {"id": "a", "provenance": "verified_observed",
                   "correct": True, "source_id": "obs-2026-01"}], SOURCES)
    assert out["conflict_count"] == 1
    assert out["measured_count"] == 0
    assert out["excluded"][0]["reason"] == "conflicting_duplicate"


def test_surrogate_and_unbounded_ids_never_echoed():
    out = census([{"id": "\ud800x", "provenance": "\ud800cat"},
                  {"id": "x" * 1000000, "provenance": "self_assessed"},
                  {"id": "sk-abcdefgh12345678",
                   "provenance": "self_assessed"}], SOURCES)
    assert out["invalid_count"] == 3
    assert all(e["id"] is None for e in out["excluded"])
    assert "sk-" not in repr(out)


def test_benign_token_like_id_works():
    out = census([{"id": "token-1", "provenance": "verified_observed",
                   "correct": True, "source_id": "obs-2026-01"}], SOURCES)
    assert out["measured_accuracy"] == 1.0


def test_hostile_mapping_and_subclasses_typed_without_echo():
    class Hostile(dict):
        def get(self, *a):
            raise RuntimeError("secret-xyz")

    class HostileStr(str):
        def strip(self):
            raise RuntimeError("secret-strip")

    out = census([Hostile(id="a"),
                  {"id": HostileStr("b"), "provenance": "self_assessed"}],
                 SOURCES)
    assert out["invalid_count"] == 2
    assert "secret" not in repr(out)


def test_credential_synonyms_leet_bare_refused_never_echoed():
    bad = ["session", "cookie-1", "my_private", "recovery", "signing",
           "master", "mnemonic", "seedphrase", "passphrase", "otp",
           "pin", "auth", "pwd", "s3cret", "p455word", "t0ken",
           "api-key", "token", "secret", "password", "passw0rd",
           "credentia1", "api-k3y", "seed-phrase", "private-key"]
    rows = [{"id": b, "provenance": "verified_observed",
             "correct": True, "source_id": "obs-2026-01"} for b in bad]
    out = census(rows, SOURCES)
    assert out["measured_count"] == 0
    assert out["invalid_count"] == len(bad)
    assert all(e["id"] is None for e in out["excluded"])
    for b in bad:
        assert b not in repr(out)


def test_credential_source_id_never_binds_and_benign_ids_score():
    out = census([{"id": "f1", "provenance": "verified_observed",
                   "correct": True, "source_id": "session"}],
                 ["session"])
    assert out["measured_count"] == 0
    benign = ["secretary", "tokenizer", "monkey", "keyboard",
              "author", "task", "risk", "token-1"]
    rows = [{"id": b, "provenance": "verified_observed",
             "correct": True, "source_id": "obs-2026-01"}
            for b in benign]
    out = census(rows, SOURCES)
    assert out["measured_count"] == len(benign)
    assert out["measured_accuracy"] == 1.0
