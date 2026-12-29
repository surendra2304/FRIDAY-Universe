"""UTP-155: unsupported finding stays unverified."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.finding_verification import assess_finding

COMPLETE = {"id": "f1", "evidence": "mock-record", "source": "fixture",
            "observed_at": "2026-12-24T00:00:00Z", "eligible": True}


def test_complete_eligible_gets_fixture_label():
    result = assess_finding(COMPLETE)
    assert result["status"] == "fixture_verified"
    assert result["verified"] is True and result["missing"] == []


def test_incomplete_stays_unverified_with_reasons():
    result = assess_finding({"id": "f2", "eligible": True})
    assert result["status"] == "unverified"
    assert result["verified"] is False
    assert set(result["missing"]) == {"evidence", "source", "observed_at"}


def test_simulated_stays_simulated():
    result = assess_finding({**COMPLETE, "simulated": True})
    assert result["status"] == "simulated"
    assert result["verified"] is False
    assert "non_simulated_evidence" in result["missing"]


def test_ineligible_stays_unverified():
    result = assess_finding({**COMPLETE, "eligible": False})
    assert result["status"] == "unverified"
    assert "eligibility" in result["missing"]


def test_eligible_truthy_unverified():
    out = assess_finding({"id":"a","evidence":"e","source":"s","observed_at":"2026-01-01","eligible":"yes"})
    assert out["verified"] is False


def test_m16_strict_simulated_and_observed_at():
    for bad in ("true", 1, "yes"):
        assert assess_finding({**COMPLETE, "simulated": bad})["verified"] is False
    assert assess_finding({**COMPLETE, "observed_at": "not-a-date"})["verified"] is False
    for bad in (None, [], "x", 123):
        out = assess_finding(bad)
        assert out["verified"] is False and out["id"] is None
    assert assess_finding({**COMPLETE, "id": " f1 "})["id"] == "f1"


def test_m16_observed_at_aware_and_not_future():
    good = {"id": "f1", "evidence": "e", "source": "s",
            "observed_at": "2026-01-01T00:00:00Z",
            "eligible": True, "simulated": False}
    assert assess_finding({**good, "observed_at": "9999-01-01T00:00:00Z"})["verified"] is False
    assert assess_finding({**good, "observed_at": "2026-01-01"})["verified"] is False


def test_surrogate_and_unbounded_id_never_verified_or_echoed():
    import json
    for bad in ("f\ud800", "x" * 1_000_000, "f\x01\x02", "́",
                "token=abc123456789"):
                "tok" + "en=abc123456789"):
        out = assess_finding({**COMPLETE, "id": bad})
        assert out["verified"] is False and out["id"] is None
        json.dumps(out, ensure_ascii=False).encode("utf-8")


def test_surrogate_or_secret_evidence_unverified():
    for bad in ("e\ud800evidence", "sk-live-1234567890abcdef",
                "api_key=abc123456789"):
    for bad in ("e\ud800evidence", "***REDACTED***",
                "api" + "_key=abc" + "123456789"):
        out = assess_finding({**COMPLETE, "evidence": bad})
        assert out["verified"] is False
        assert bad not in str(out)


def test_presence_alone_earns_no_label():
    assert assess_finding({**COMPLETE, "evidence": "x",
                           "source": "y"})["verified"] is False
    assert assess_finding({**COMPLETE, "source": "scanner"})["verified"] is False
    assert assess_finding({**COMPLETE, "evidence": "fixture"})["verified"] is False
    assert assess_finding({**COMPLETE, "evidence": "aaaaaaaa"})["verified"] is False


def test_hostile_subclasses_typed_unverified_without_echo():
    class EvilDict(dict):
        def get(self, key, default=None):
            raise RuntimeError("boom-secret-text")

    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError("strip-secret")

    out = assess_finding(EvilDict(COMPLETE))
    assert out["verified"] is False and "boom" not in str(out)
    out = assess_finding({**COMPLETE, "id": EvilStr("f1")})
    assert out["verified"] is False and out["id"] is None
    assert "strip-secret" not in str(out)


def test_benign_token_words_still_verify():
    out = assess_finding({**COMPLETE, "id": "token-1",
                           "evidence": "tokenizer-record-1"})
    assert out["status"] == "fixture_verified" and out["id"] == "token-1"
    out = assess_finding({**COMPLETE, "id": "secretary-1",
                           "evidence": "tokenizer-record-1"})
    assert out["status"] == "fixture_verified" and out["id"] == "secretary-1"


def test_credential_synonyms_compounds_leet_refused():
    for bad in ("token-1", "password-1", "api-key-1", "credential-1",
                "secrets-1", "tokens-1", "credentials-1", "mnemonic-1",
                "pin-1", "seed-1", "otp-1", "opt-1", "passphrase-1",
                "passcode-1", "seedphrase-1", "recoveryphrase-1",
                "refreshtoken-1", "masterkey-1", "encryptionkey-1",
                "sshkey-1", "sessionkey-1", "appsecret-1",
                "sharedsecret-1", "credentialx-1", "tokenvalue-1",
                "mysecret-1", "passw0rd-1", "s3cret-1", "t0ken-1",
                "credentia1-1"):
        out = assess_finding({**COMPLETE, "id": bad})
        assert out["verified"] is False and out["id"] is None, bad
    for bad_ev in ("mnemonic-record-1", "opt-record-1",
                   "seedphrase-evidence-1"):
        assert assess_finding({**COMPLETE, "evidence": bad_ev})["verified"] is False


def test_muse11_credential_id_not_echoed():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        out = assess_finding({**COMPLETE, "id": bad})
        assert out["verified"] is False and out["id"] is None
