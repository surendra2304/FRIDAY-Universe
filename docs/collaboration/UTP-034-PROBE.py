"""UTP-034 probe: quota admission without spending real quota.

Run from repo root: python3 docs/collaboration/UTP-034-PROBE.py
Local fixture only; no keys, no network.
"""
import importlib.util
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "quota_ledger", ROOT / "Inference/app/providers/quota_ledger.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
NOW = 1766572800.0
checks = []

def check(name, cond):
    checks.append(bool(cond))
    print(("PASS" if cond else "FAIL"), name)

def ledger(**kw):
    return q.QuotaLedger(ledger_dir=pathlib.Path(tempfile.mkdtemp()), **kw)

led = ledger(daily_limits={"provider-a": 1})
check("first admission reserves", led.admission(provider="provider-a", model="m", now=NOW)["allowed"])
check("second admission denied (reservation)", not led.admission(provider="provider-a", model="m", now=NOW)["allowed"])
led.record(provider="provider-a", model="m", outcome="success", ts=NOW)
check("record consumed reservation once", led.snapshot(now=NOW)["providers"]["provider-a"]["daily_buckets"][0]["requests"] == 1)
secret = "sk-" + "A" * 24
adm = ledger().admission(provider=secret, model=secret, now=NOW)
check("credential identity denied, not echoed", not adm["allowed"] and secret.lower() not in str(adm))
check("blank provider denied", not ledger().admission(provider=" ", now=NOW)["allowed"])
check("int provider denied", not ledger().admission(provider=123, now=NOW)["allowed"])
led = ledger(daily_limits={"provider-a": 1})
led.record(provider="provider-a", model="m", outcome="success", ts=NOW)
check("fullwidth shadow capped", not led.admission(provider="ｐrovider-a", model="m", now=NOW)["allowed"])
check("forged key_fp denied", not ledger().admission(provider="gemini", model="m", key_fp=" abc ", now=NOW)["allowed"])
check("daily_limits bounded", len(ledger(daily_limits={f"p{i}": 1 for i in range(5000)}).snapshot(now=NOW)["limits"]["daily_limits"]) <= 128)
check("benign secretary/tokenizer admitted", ledger().admission(provider="secretary", model="tokenizer", now=NOW)["allowed"])
print(f"{sum(checks)}/{len(checks)} probe checks passed")
raise SystemExit(0 if all(checks) else 1)
