"""UTP-007: formatter through the consumer harness."""

from app.tools.source_receipt_formatter import (
    ARTIFACT_REVISION, consume, format_source_receipt)

FIXTURE = {"source_url": "https://example.invalid/source/1",
           "timestamp": "2026-12-24T10:00:00Z"}


def test_consumer_returns_expected_url_and_timestamp():
    view = consume(FIXTURE)
    assert view["consumer_status"] == "formatted"
    assert view["source_url"] == "https://example.invalid/source/1"
    assert view["timestamp"] == "2026-12-24T10:00:00Z"
    assert view["artifact_revision"] == ARTIFACT_REVISION
    assert view["error_code"] is None


def test_missing_input_fails_clearly():
    view = consume(None)
    assert view["consumer_status"] == "missing_input"
    assert view["source_url"] is None
    assert view["error_code"] == "missing_input"


def test_malformed_receipts_never_invent_a_source():
    bad = [
        "not-a-receipt", 42, {},
        {"source_url": " ", "timestamp": "2026-12-24T10:00:00Z"},
        {"source_url": "ftp://example.invalid/x",
         "timestamp": "2026-12-24T10:00:00Z"},
        {"source_url": "https://example.invalid/x", "timestamp": " "},
        {"source_url": "https://example.invalid/x",
         "timestamp": "not-a-date"},
        {"source_url": "https://example.invalid/x",
         "timestamp": 10**400},
        {"source_url": "https://example.invalid/x",
         "timestamp": float("nan")},
        {"source_url": "https://exam ple.invalid/x",
         "timestamp": "2026-12-24T10:00:00Z"},
    ]
    for receipt in bad:
        result = format_source_receipt(receipt)
        assert result["complete"] is False, receipt
        assert result["source_url"] is None, receipt
        assert result["error_code"] == "malformed_receipt", receipt


def test_padded_url_rejected_numeric_timestamp_kept():
    # Strict disposition: padded URL rejected whole, never stripped.
    result = format_source_receipt(
        {"url": " https://example.invalid/a ", "observed_at": 1766570400})
    assert result["complete"] is False
    assert result["accepted"] is False
    assert result["source_url"] is None
    clean = format_source_receipt(
        {"url": "https://example.invalid/a", "observed_at": 1766570400})
    assert clean["complete"] is True
    assert clean["source_url"] == "https://example.invalid/a"
    assert clean["timestamp"] == 1766570400


def test_url_userinfo_credentials_never_in_output():
    # Strict disposition: userinfo URL rejected whole, never stripped,
    # so the credential can never reach the output.
    result = format_source_receipt(
        {"source_url": "https://user:s3cret@example.invalid/source/1",
         "timestamp": "2026-12-24T10:00:00Z"})
    assert result["complete"] is False
    assert result["accepted"] is False
    assert result["source_url"] is None
    assert "s3cret" not in str(result)
    view = consume({"source_url": "https://token@example.invalid/x",
                    "timestamp": "2026-12-24T10:00:00Z"})
    assert view["source_url"] is None
    assert "token@" not in str(view)


def test_bad_port_ipv6_and_empty_host_typed_malformed():
    for url in ("https://user:pass@example.invalid:99999/x",
                "https://[::1/x",
                "https://user@/x",
                "https:///x"):
        result = format_source_receipt(
            {"source_url": url, "timestamp": "2026-12-24T10:00:00Z"})
        assert result["complete"] is False, url
        assert result["error_code"] == "malformed_receipt", url
        assert result["source_url"] is None, url


def test_m16_far_future_and_surrogate_rejected():
    assert format_source_receipt(
        {"source_url": "https://example.com/\ud800", "timestamp": 1})["complete"] is False
    assert format_source_receipt(
        {"source_url": "https://example.com",
         "timestamp": "2999-01-01T00:00:00Z"})["complete"] is False
    assert format_source_receipt(
        {"source_url": "https://example.com", "timestamp": 99999999999})["complete"] is False


def test_m16_ipv6_userinfo_rejected_brackets_kept_without_userinfo():
    r = format_source_receipt({"source_url": "https://u:p@[::1]:8443/x", "timestamp": 1})
    assert r["complete"] is False and r["source_url"] is None
    r = format_source_receipt({"source_url": "https://[::1]:8443/x", "timestamp": 1})
    assert r["source_url"] == "https://[::1]:8443/x"


def test_m16_credential_path_rejected():
    r = format_source_receipt({"source_url": "https://example.com/token/abc", "timestamp": 1})
    assert r["complete"] is False


def test_m16_bool_timestamp_rejected():
    r = format_source_receipt({"source_url": "https://example.com/x", "timestamp": True})
    assert r["complete"] is False


def test_m16_credential_host_rejected():
    out = format_source_receipt({"source_url": "https://token.example.com/a", "timestamp": "2026-12-25T00:00:00+00:00"})
    assert out["accepted"] is False


def test_m16_padded_url_rejected():
    out = format_source_receipt({"source_url": " https://example.com/a ", "timestamp": "2026-12-25T00:00:00+00:00"})
    assert out["complete"] is False


def test_m16_padded_timestamp_rejected():
    out = format_source_receipt({"source_url": "https://example.com/a", "timestamp": " 2026-12-25T00:00:00+00:00 "})
    assert out["complete"] is False


def test_m16_userinfo_url_rejected():
    out = format_source_receipt({"source_url": "https://user:pass@example.com/a", "timestamp": "2026-12-25T00:00:00+00:00"})
    assert out["complete"] is False


def test_m16_pre_epoch_timestamp_rejected():
    out = format_source_receipt({"source_url": "https://example.com/a", "timestamp": "1960-01-01T00:00:00+00:00"})
    assert out["complete"] is False


def test_m16_credential_path_prefix_rejected():
    out = format_source_receipt({"source_url": "https://example.com/sk_live_x", "timestamp": 1})
    assert out["complete"] is False


def test_m16_akia_path_rejected():
    r = format_source_receipt({"source_url": "https://example.com/AKIAIOSFODNN7EXAMPLE", "timestamp": 1})
    assert r["status"] == "malformed_receipt"
    assert r["source_url"] is None


def test_m16_akia_host_rejected():
    r = format_source_receipt({"source_url": "https://akia.example.com/x", "timestamp": 1})
    assert r["status"] == "malformed_receipt"
    assert r["source_url"] is None


def test_m16_credential_variants_never_formatted():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123", "%74oken", "\u0301\u0302"):
        result = format_source_receipt({"source_url": f"https://example.test/{bad}", "timestamp": 1700000000})
        assert result["status"] != "formatted", bad
        assert bad not in _json.dumps(result), bad


def test_x3_benign_host_label_and_accepted_field():
    r = format_source_receipt(
        {"source_url": "https://secretary.example.com/a", "timestamp": 1})
    assert r["complete"] is True and r["accepted"] is True
    r = format_source_receipt(
        {"source_url": "https://secret.example.com/a", "timestamp": 1})
    assert r["complete"] is False and r["accepted"] is False


def test_muse11_residual_variants():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        assert format_source_receipt({"source_url": f"https://example.invalid/{bad}", "timestamp": "2026-12-24T10:00:00Z"})["complete"] is False
    assert format_source_receipt({"source_url": "https://example.invalid/secretary-1", "timestamp": "2026-12-24T10:00:00Z"})["complete"] is True


def test_muse11_host_variants():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        assert format_source_receipt({"source_url": f"https://{bad}.example.invalid/x", "timestamp": "2026-12-24T10:00:00Z"})["complete"] is False
    assert format_source_receipt({"source_url": "https://example.invalid/secretary-1/x", "timestamp": "2026-12-24T10:00:00Z"})["complete"] is True


def test_secretary1_segment_does_not_disable_path_screen():
    # Muse 18 NEEDS WORK 8166812164 on #5142: the exact secretary-1
    # segment is benign, but it must not exempt the rest of the path.
    for bad in ("secretary-1/adminsecret", "secretary-1/mycredential",
                "adminsecret/secretary-1", "secretary-1/secretary-1/token1"):
        r = format_source_receipt(
            {"source_url": f"https://example.invalid/{bad}",
             "timestamp": "2026-12-24T10:00:00Z"})
        assert r["complete"] is False, bad
        assert r["source_url"] is None, bad
    for good in ("secretary-1", "secretary-1/x", "x/secretary-1/y"):
        r = format_source_receipt(
            {"source_url": f"https://example.invalid/{good}",
             "timestamp": "2026-12-24T10:00:00Z"})
        assert r["complete"] is True, good


def test_tp8_credential_cohort_path_and_host():
    # Muse TP8 NEEDS WORK 8168349819 on #5245: credential cohort
    # echoed in path/host; benign secretary/tokenizer over-refused.
    for bad in ("mnemonic", "pin", "seed", "seeds", "otp",
                "passphrase", "passcode", "seedphrase",
                "recoveryphrase", "masterkey", "encryptionkey",
                "sshkey", "sessionkey", "seedx", "passphrasex",
                "passcodex", "opt-1", "passw0rd", "s3cret", "t0ken",
                "credentia1-1", "secretary-1/seed-1"):
        r = format_source_receipt(
            {"source_url": f"https://example.invalid/{bad}",
             "timestamp": "2026-12-24T10:00:00Z"})
        assert r["complete"] is False, bad
        assert r["source_url"] is None, bad
    for bad_host in ("mnemonic", "seed", "otp", "passphrase",
                     "masterkey-1"):
        r = format_source_receipt(
            {"source_url": f"https://{bad_host}.example.invalid/x",
             "timestamp": "2026-12-24T10:00:00Z"})
        assert r["complete"] is False, bad_host
        assert r["source_url"] is None, bad_host
    for good in ("secretary", "secretary/notes", "tokenizer-1",
                 "secretary-1", "secretary-1/x"):
        r = format_source_receipt(
            {"source_url": f"https://example.invalid/{good}",
             "timestamp": "2026-12-24T10:00:00Z"})
        assert r["complete"] is True, good
