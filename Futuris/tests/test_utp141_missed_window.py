"""UTP-141 regression: missed scheduler window stays incomplete through recovery."""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "window_ledger", ROOT / "Futuris/futuris/infra/window_ledger.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _ledger(tmp_path):
    led = mod.WindowLedger(tmp_path / "ledger.json")
    for wid, s, e in (("w1", 0, 60), ("w2", 60, 120), ("w3", 120, 180)):
        led.expect(wid, s, e)
    return led


def test_missed_window_stays_missing_after_recovery(tmp_path):
    led = _ledger(tmp_path)
    led.complete("w1", output_count=7, run_started_at=5, run_finished_at=9)
    assert [m["window_id"] for m in led.sweep(now=125)] == ["w2"]
    led.complete("w3", output_count=4, run_started_at=126, run_finished_at=130)
    cov = led.coverage()
    assert cov["missed_window_ids"] == ["w2"] and cov["complete"] is False
    assert cov["measured_output_count"] == 11 and cov["completed"] == 2
    assert led.get("w2")["output_count"] is None


def test_missed_window_cannot_be_backfilled(tmp_path):
    led = _ledger(tmp_path)
    led.sweep(now=121)
    with pytest.raises(mod.WindowConflictError):
        led.complete("w2", output_count=1, run_started_at=122, run_finished_at=123)
    assert led.get("w2")["status"] == "missed"


def test_replay_no_duplicate_and_restart(tmp_path):
    led = _ledger(tmp_path)
    led.complete("w1", output_count=3, run_started_at=1, run_finished_at=2)
    replay = led.complete("w1", output_count=3, run_started_at=50, run_finished_at=51)
    assert replay["run_started_at"] == 1
    led.sweep(now=200)
    again = mod.WindowLedger(tmp_path / "ledger.json")
    assert again.coverage()["missed_window_ids"] == ["w2", "w3"]
    assert again.coverage()["measured_output_count"] == 3


def test_conflicting_bounds_and_corrupt_store(tmp_path):
    led = _ledger(tmp_path)
    with pytest.raises(mod.WindowConflictError):
        led.expect("w1", 0, 61)
    assert led.expect("w1", 0, 60)["status"] == "expected"  # idempotent
    (tmp_path / "ledger.json").write_text("{bad", encoding="utf-8")
    with pytest.raises(mod.WindowLedgerUnavailableError):
        mod.WindowLedger(tmp_path / "ledger.json")


def test_unknown_window_and_bad_count(tmp_path):
    led = _ledger(tmp_path)
    with pytest.raises(KeyError):
        led.complete("nope", output_count=1, run_started_at=0, run_finished_at=1)
    with pytest.raises(ValueError):
        led.complete("w1", output_count=-1, run_started_at=0, run_finished_at=1)


def test_m16_fabricated_persisted_and_bad_bounds_rejected(tmp_path):
    import json
    led = _ledger(tmp_path)
    assert mod.WindowLedger(tmp_path / "empty.json").coverage()["complete"] is False
    for bad in (True, float("nan"), float("inf"), "1"):
        with pytest.raises(ValueError):
            led.expect("wx", bad, 999)
    for started in (-1, 60, 1000, float("nan"), "1", True):
        with pytest.raises(ValueError):
            led.complete("w1", output_count=1, run_started_at=started, run_finished_at=61)
    for badnow in (float("nan"), float("inf"), "x", None, True):
        with pytest.raises(ValueError):
            led.sweep(now=badnow)
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"schema": mod.SCHEMA, "windows": {"w9": {
        "window_id": "w9", "start": 0, "end": 60, "status": "completed",
        "output_count": 999, "run_started_at": 1000, "run_finished_at": 1001}}}))
    with pytest.raises(mod.WindowLedgerUnavailableError):
        mod.WindowLedger(path)


def test_m16_huge_window_bounds_typed(tmp_path):
    import pytest
    ledger = mod.WindowLedger(tmp_path / "ledger.json")
    with pytest.raises(ValueError):
        ledger.expect("w-huge", 10**400, 10**400 + 1)


def test_two_instances_no_lost_update(tmp_path):
    path = tmp_path / "ledger.json"
    a = mod.WindowLedger(path)
    b = mod.WindowLedger(path)
    a.expect("a1", 0, 60)
    b.expect("b1", 60, 120)
    assert a.get("b1") is not None and b.get("a1") is not None
    a.complete("a1", output_count=2, run_started_at=1, run_finished_at=2)
    assert b.coverage()["measured_output_count"] == 2
    assert mod.WindowLedger(path).coverage()["windows_total"] == 2


def test_fabricated_persisted_records_rejected(tmp_path):
    import json
    base = {"window_id": "w9", "start": 0, "end": 60, "status": "completed",
            "output_count": 999, "run_started_at": 5, "run_finished_at": 6}
    for payload in (
        {"schema": mod.SCHEMA, "windows": {"w9": base}},
        {"schema": mod.SCHEMA, "windows": {"w9": {**base, "extra": 1}},
         "integrity": "0" * 64},
        {"schema": mod.SCHEMA, "windows": {"w9": base},
         "integrity": "0" * 64, "top": 1},
    ):
        path = tmp_path / "ledger.json"
        path.write_text(json.dumps(payload))
        with pytest.raises(mod.WindowLedgerUnavailableError):
            mod.WindowLedger(path)


def test_tampered_ledger_not_overwritten(tmp_path):
    import json
    led = _ledger(tmp_path)
    path = tmp_path / "ledger.json"
    data = json.loads(path.read_text())
    data["windows"]["w1"]["status"] = "completed"
    data["windows"]["w1"].update(output_count=999, run_started_at=1,
                                  run_finished_at=2)
    path.write_text(json.dumps(data))
    with pytest.raises(mod.WindowLedgerUnavailableError):
        led.coverage()
    with pytest.raises(mod.WindowLedgerUnavailableError):
        led.expect("w4", 180, 240)


def test_window_id_bounds_and_shape(tmp_path):
    led = mod.WindowLedger(tmp_path / "ledger.json")
    for bad in ("\ud800x", "x" * 1_000_000, "sk-12345678abcd", "  ", None, 7):
        with pytest.raises(ValueError):
            led.expect(bad, 0, 60)
    assert led.expect("secretary-1", 0, 60)["window_id"] == "secretary-1"
    assert led.get("\ud800x") is None


def test_huge_count_and_finish_rejected(tmp_path):
    led = _ledger(tmp_path)
    with pytest.raises(ValueError):
        led.complete("w1", output_count=10**400,
                     run_started_at=1, run_finished_at=2)
    with pytest.raises(ValueError):
        led.complete("w1", output_count=1,
                     run_started_at=1, run_finished_at=1e308)
    assert led.get("w1")["status"] == "expected"
    assert led.coverage()["measured_output_count"] == 0


def test_overlapping_windows_refused_no_double_count(tmp_path):
    led = mod.WindowLedger(tmp_path / "ledger.json")
    led.expect("o1", 0, 60)
    for wid, s, e in (("o2", 0, 60), ("o3", 30, 90), ("o4", 59, 61)):
        with pytest.raises(mod.WindowConflictError):
            led.expect(wid, s, e)
    led.expect("o5", 60, 120)  # adjacent is fine
    led.complete("o1", output_count=5, run_started_at=1, run_finished_at=2)
    assert led.coverage()["measured_output_count"] == 5


def test_hostile_subclasses_refused(tmp_path):
    class BadStr(str):
        def strip(self, *a):
            raise RuntimeError("caller text")
    led = mod.WindowLedger(tmp_path / "ledger.json")
    with pytest.raises(ValueError):
        led.expect(BadStr("w1"), 0, 60)
    led.expect("w1", 0, 60)
    with pytest.raises(ValueError):
        led.complete("w1", output_count=True,
                     run_started_at=1, run_finished_at=2)


def test_credential_window_ids_refused_without_echo(tmp_path):
    led = mod.WindowLedger(tmp_path / "ledger.json")
    cohort = ("session", "cookie", "private", "recovery", "signing",
              "master", "mnemonic", "seedphrase", "passphrase", "otp",
              "pin", "seed", "passkey", "auth", "key", "token", "api-key",
              "password", "secret-1", "s3ss10n-1", "secrets-1",
              "secretvalue", "thesecret", "admin:hunter2", "user:pass@host")
    for bad in cohort:
        with pytest.raises(ValueError) as exc:
            led.expect(bad, 0, 60)
        assert bad not in str(exc.value)
        assert led.get(bad) is None
    assert led.coverage()["windows_total"] == 0
    for i, good in enumerate(("secretary-1", "tokenizer-1", "monkey-1",
                              "keyboard-1", "author-1", "task-1")):
        assert led.expect(good, i * 60, i * 60 + 60)["window_id"] == good


def test_shadow_separator_window_ids_one_record(tmp_path):
    led = mod.WindowLedger(tmp_path / "ledger.json")
    assert led.expect("w/1", 0, 60)["window_id"] == "w-1"
    for shadow in ("w-1", "w_1", "w.1", "w:1", "w 1"):
        assert led.expect(shadow, 0, 60)["window_id"] == "w-1"
        assert led.get(shadow)["window_id"] == "w-1"
    assert led.coverage()["windows_total"] == 1
    led.sweep(now=61)
    assert led.coverage()["missed_window_ids"] == ["w-1"]


def test_credential_synonym_compound_affixed_ids_refused(tmp_path):
    led = mod.WindowLedger(tmp_path / "ledger.json")
    cohort = ("keystore", "totp", "mfa", "2fa", "webauthn", "certificate",
              "biometric", "keycard", "accesscard", "smartcard",
              "authenticator", "clientsecret", "accesstoken",
              "userpassword", "yubikey", "securitykey", "encryptionkey",
              "hardwarekey", "keypair", "keyring", "keychain",
              "backupcode", "verificationcode", "xsecret", "secretx",
              "xsession", "sessionx", "keystore-1", "certificate-1")
    for bad in cohort:
        with pytest.raises(ValueError) as exc:
            led.expect(bad, 0, 60)
        assert bad not in str(exc.value)
        assert led.get(bad) is None
    assert led.coverage()["windows_total"] == 0
    for i, good in enumerate(("secretary-1", "tokenizer-1", "monkey-1",
                              "keyboard-1", "author-1", "task-1",
                              "passport-1", "mastermind-1", "seedling-1",
                              "pineapple-1")):
        assert led.expect(good, i * 60, i * 60 + 60)["window_id"] == good
