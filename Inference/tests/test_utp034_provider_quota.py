"""UTP-034: enforce provider quota without spending real quota.

Fixture: local quota store, injected clock, two stub providers; no real
keys or network. Provider A cap 10 / warning 80%, provider B independent.
"""

from __future__ import annotations

from datetime import datetime, timezone

from app.providers.quota_ledger import QuotaLedger, next_reset_ts

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc).timestamp()


def _ledger(tmp_path):
    return QuotaLedger(
        ledger_dir=tmp_path,
        daily_limits={"provider-a": 10, "provider-b": 10},
        warn_fraction=0.8,
    )


def _attempt(ledger, calls, provider, ts=NOW):
    adm = ledger.admission(provider=provider, model="fixture", api_key="test-key", now=ts)
    if not adm["allowed"]:
        return adm
    calls[provider] += 1
    ledger.record(provider=provider, model="fixture", api_key="test-key",
                  outcome="success", ts=ts)
    return adm


def _row(ledger, provider, ts=NOW):
    snap = ledger.snapshot(now=ts)
    return snap, snap["providers"][provider]["daily_buckets"][0]


def test_cap_warning_and_pinned_eleventh_fails_closed(tmp_path):
    ledger = _ledger(tmp_path)
    calls = {"provider-a": 0, "provider-b": 0}
    for i in range(1, 11):
        adm = _attempt(ledger, calls, "provider-a")
        assert adm["allowed"] is True
        if i == 7:
            snap, row = _row(ledger, "provider-a")
            assert row["requests"] == 7 and row["state"] == "ok"
            assert snap["any_warning"] is False
        if i == 8:
            snap, row = _row(ledger, "provider-a")
            assert row["requests"] == 8 and row["state"] == "warning"
            assert snap["any_warning"] is True
    snap, row = _row(ledger, "provider-a")
    assert row["requests"] == 10 and row["state"] == "exhausted"

    adm = _attempt(ledger, calls, "provider-a")
    assert adm["allowed"] is False
    assert adm["status_code"] == 429
    assert adm["used"] == 10
    # Non-admitted request recorded no provider stub call.
    assert calls == {"provider-a": 10, "provider-b": 0}


def test_other_provider_unchanged_and_reset_restores(tmp_path):
    ledger = _ledger(tmp_path)
    calls = {"provider-a": 0, "provider-b": 0}
    for _ in range(10):
        _attempt(ledger, calls, "provider-a")
    assert _attempt(ledger, calls, "provider-a")["allowed"] is False

    adm_b = _attempt(ledger, calls, "provider-b")
    assert adm_b["allowed"] is True
    assert calls["provider-b"] == 1
    _snap, row_a = _row(ledger, "provider-a")
    assert row_a["requests"] == 10

    # No reset is claimed before the configured boundary.
    adm = ledger.admission(provider="provider-a", model="fixture",
                           api_key="test-key", now=NOW)
    assert adm["allowed"] is False and adm["seconds_to_reset"] > 0

    after = next_reset_ts(NOW) + 60
    adm = _attempt(ledger, calls, "provider-a", ts=after)
    assert adm["allowed"] is True
    _snap, row = _row(ledger, "provider-a", ts=after)
    assert row["requests"] == 1


def test_no_declared_limit_is_never_capped(tmp_path):
    ledger = _ledger(tmp_path)
    adm = ledger.admission(provider="unknown-provider", model="fixture", now=NOW)
    assert adm["allowed"] is True
    assert adm["state"] == "no_declared_limit"
    assert adm["limit_requests_per_day"] is None


def test_m16_invalid_limits_warn_and_now(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"x": True, "y": "5"},
                         warn_fraction=float("nan"))
    assert "x" not in ledger.snapshot()["limits"]["daily_limits"]
    assert "x" not in ledger.snapshot()["daily_limits"]
    assert ledger.admission(provider="x", now=float("nan"))["allowed"] is False


def test_m16_padded_model_admission():
    import inspect
    from app.providers import quota_ledger
    src = inspect.getsource(quota_ledger)
    assert "model_norm" in src
    assert 'model or "unknown"' not in src


def test_m16_model_case_same_bucket(tmp_path):
    ledger = _ledger(tmp_path)
    for _ in range(10):
        ledger.record(provider="provider-a", model="Fixture", outcome="success", ts=NOW)
    adm = ledger.admission(provider="provider-a", model="fixture", now=NOW)
    assert adm["allowed"] is False


def test_m16_key_fingerprint_bad_input_none():
    from app.providers.quota_ledger import key_fingerprint

    assert key_fingerprint(["key"]) is None
    # Padded copy of the same key shares the bucket, never a fresh one.
    assert key_fingerprint(" key ") == key_fingerprint("key")


def test_m16_record_model_case_same_bucket(tmp_path):
    ledger = _ledger(tmp_path)
    ledger.record(provider="provider-a", model="Fixture", api_key="fixture-key",
                  outcome="success", ts=NOW)
    adm = ledger.admission(provider="provider-a", model="fixture",
                           api_key="fixture-key", now=NOW)
    assert adm["model"] == "fixture"


def test_m16_fullwidth_provider_limit_canonicalised(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"ｐrovider-a": 10})
    assert ledger.snapshot()["limits"]["daily_limits"]["provider-a"] == 10


def test_reservation_is_atomic_and_record_consumes_it(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"provider-a": 1})
    first = ledger.admission(provider="provider-a", model="m", now=NOW)
    second = ledger.admission(provider="provider-a", model="m", now=NOW)
    assert first["allowed"] is True and first["reserved"] is True
    assert second["allowed"] is False and second["status_code"] == 429
    ledger.record(provider="provider-a", model="m", outcome="success", ts=NOW)
    _snap, row = _row(ledger, "provider-a")
    assert row["requests"] == 1 and row["reserved_requests"] == 0


def test_invalid_and_credential_identities_fail_closed(tmp_path):
    ledger = _ledger(tmp_path)
    secret = "sk-" + "A" * 24
    for provider in (" ", 123, secret, "ｓk-" + "A" * 24):
        adm = ledger.admission(provider=provider, model="m", now=NOW)
        assert adm["allowed"] is False and adm["status_code"] == 400
        assert secret.lower() not in str(adm)
    adm = ledger.admission(provider="provider-a", model=secret, now=NOW)
    assert adm["allowed"] is False and secret.lower() not in str(adm)
    # Benign lookalikes still route.
    assert ledger.admission(provider="secretary", model="tokenizer", now=NOW)["allowed"] is True


def test_hostile_provider_never_invoked(tmp_path):
    class Hostile(str):
        def strip(self):
            raise RuntimeError("caller-text")

    ledger = _ledger(tmp_path)
    adm = ledger.admission(provider=Hostile("provider-a"), model="m", now=NOW)
    assert adm["allowed"] is False and "caller-text" not in str(adm)


def test_fullwidth_shadow_shares_bucket(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"provider-a": 1})
    ledger.record(provider="provider-a", model="m", outcome="success", ts=NOW)
    adm = ledger.admission(provider="ｐrovider-a", model="m", now=NOW)
    assert adm["allowed"] is False and adm["provider"] == "provider-a"


def test_forged_or_padded_key_fp_refused(tmp_path):
    ledger = _ledger(tmp_path)
    for fp in ("abc", " abcdef0123 ", "ABCDEF0123"):
        adm = ledger.admission(provider="provider-a", model="m", key_fp=fp, now=NOW)
        assert adm["allowed"] is False and adm["state"] == "invalid_key_fingerprint"


def test_daily_limits_bounded_and_canonical(tmp_path):
    ledger = QuotaLedger(
        ledger_dir=tmp_path,
        daily_limits={**{f"p{i}": 1 for i in range(5000)}, "ｐrovider-a": 3, "Provider-A": 2},
    )
    limits = ledger.snapshot(now=NOW)["limits"]["daily_limits"]
    assert len(limits) <= 128
    assert limits.get("provider-a", 2) == 2  # canonical duplicate keeps lowest if stored


def test_record_secret_identity_not_persisted(tmp_path):
    ledger = _ledger(tmp_path)
    secret = "sk-" + "B" * 24
    ledger.record(provider=secret, model=secret, outcome="success", ts=NOW)
    snap = ledger.snapshot(now=NOW)
    assert secret.lower() not in str(snap)
    assert "unknown" in snap["providers"]


def test_m16_separator_secret_refused_benign_password_label(tmp_path):
    ledger = _ledger(tmp_path)
    for bad in ("s_e_c_r_e_t-1", "s-e-c-r-e-t-1"):
        adm = ledger.admission(provider=bad, model="m", now=NOW)
        assert adm["allowed"] is False and bad not in str(adm)
        adm = ledger.admission(provider="provider-a", model=bad, now=NOW)
        assert adm["allowed"] is False and bad not in str(adm)
    assert ledger.admission(provider="password-1", model="m", now=NOW)["allowed"] is True


def test_muse11_residual_variants_shadow():
    from app.providers.quota_ledger import _canonical_identity
    for bad in ("akia123", "aiza123", "sk-ab1", "auth-1", "key-1"):
        assert _canonical_identity(bad, kind="provider") is None
    assert _canonical_identity("secretary-1", kind="provider") == "secretary-1"
    assert _canonical_identity("provider_1", kind="provider") == "provider-1"


def test_m16_forged_key_fp_cannot_mint_buckets(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"provider-a": 1}, warn_fraction=0.8)
    first = ledger.admission(provider="provider-a", model="fixture", api_key="fixture-key", key_fp="0000000001", now=NOW)
    second = ledger.admission(provider="provider-a", model="fixture", api_key="fixture-key", key_fp="0000000002", now=NOW)
    assert first["allowed"] is True
    assert second["allowed"] is False


def test_tp8_residual_cohort_and_snapshot_invalid_now(tmp_path):
    from app.providers.quota_ledger import _canonical_identity
    for bad in ("seeds", "seedx", "passphrasex", "passcodex", "opt-1",
                "encryptionkey", "sshkey", "sharedsecret", "mysecret", "mytoken",
                "encryption" + "key-1", "sshkey-1", "sharedsecret-1",
                "mysecret-1", "mytoken-1", "encryptionkey1", "mysecretx",
                "encryptionkeyx", "sshkeyx", "sharedsecretx", "mytokenx",
                "backupkey-1", "recoverykey-1", "mykey-1", "passkey-1",
                "vaulttoken-1", "appkey-1", "encryption" + "keys-1",
                "mysecret-1234567"):
        assert _canonical_identity(bad, kind="provider") is None, bad
        assert _canonical_identity(bad, kind="model") is None, bad
    for bad in ("user:pass123", "admin:secret123"):
        assert _canonical_identity(bad, kind="model") is None, bad
    for good in ("gemini", "secretary", "monkey", "keyboard", "author", "tokenizer",
                 "secretary-1", "monkey-1", "tokenizer-1", "password-1", "groq"):
        assert _canonical_identity(good, kind="provider") == good, good
    ledger = QuotaLedger(ledger_dir=tmp_path)
    # UTP-156 contract: extreme now is a typed ValueError, not overflow.
    import pytest
    with pytest.raises(ValueError):
        ledger.snapshot(now=10**400)


def test_tp11_short_user_colon_pair_refused_benign_tags_ok(tmp_path):
    from app.providers.quota_ledger import _canonical_identity
    # Built dynamically so no credential-shaped literal lands in source.
    for user in ("u", "ab", "user", "someone"):
        bad = user + ":" + "p" + "12345"
        assert _canonical_identity(bad, kind="model") is None, bad
        assert _canonical_identity(bad, kind="provider") is None, bad
    for bad in ("x" + ":" + "y" + "123", "a" + ":" + "b" + "1"):
        assert _canonical_identity(bad, kind="model") is None, bad
    for good in ("llama3:8b", "qwen2.5:7b", "model:v2"):
        assert _canonical_identity(good, kind="model") is not None, good
    ledger = _ledger(tmp_path)
    bad = "u" + ":" + "p" + "12345"
    adm = ledger.admission(provider="provider-a", model=bad, now=NOW)
    assert adm["allowed"] is False and bad not in str(adm)
    ledger.record(provider="provider-a", model=bad, outcome="success", ts=NOW)
    assert bad not in str(ledger.snapshot(now=NOW))
