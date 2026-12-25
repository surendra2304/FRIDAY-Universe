"""UTP-073: stop waiting for a hung checker without marking passed."""
from __future__ import annotations
import asyncio, copy, hashlib, hmac, json, math, re, secrets, time, unicodedata
from typing import Any, Awaitable, Callable, Iterable, Mapping

def _clean_stage(stage):
    if type(stage) is not str:
        return None
    if stage != stage.strip() or stage != stage.lower():
        return None
    cleaned = unicodedata.normalize("NFKC", stage).strip()
    if not cleaned or len(cleaned) > 512 or any(marker in cleaned.lower() for marker in ("sk_live_", "eyj")) or re.search(r"(secret|token|password|api[_-]?key)", cleaned, re.I) or any(
            unicodedata.category(ch).startswith("C") for ch in cleaned):
        return None
    return cleaned

_TOKEN = secrets.token_hex(16)
def _json_safe(value):
    try:
        text = json.dumps(copy.deepcopy(value))
    except Exception:
        return None
    if len(text) > 8192 or any(marker in text.lower() for marker in ("sk_live_", "eyj")) or re.search(r"(secret|token|password|api[_-]?key)", unicodedata.normalize("NFKC", text), re.I):
        return {"redacted": True}
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return {"redacted": True}
    return json.loads(text)
def _bind(receipt):
    payload = json.dumps({k: receipt[k] for k in ("status","passed","executed","stage")}, sort_keys=True)
    receipt["binding"] = hmac.new(_TOKEN.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return receipt

async def run_checker_with_deadline(checker, *, stage, deadline_seconds):
    stage_clean = _clean_stage(stage)
    try:
        deadline_ok = (type(deadline_seconds) in (int, float)
                       and math.isfinite(float(deadline_seconds))
                       and 0 < deadline_seconds <= 3600)
    except OverflowError:
        deadline_ok = False
    if stage_clean is None or not deadline_ok or not callable(checker):
        return {"status":"invalid","passed":False,"executed":False,"stage":stage_clean,
                "deadline_seconds":deadline_seconds if deadline_ok else None,
                "elapsed_seconds":0,"cleanup":"not_required"}
    stage = stage_clean
    started = time.perf_counter()
    def receipt(status, passed, executed, cleanup, **extra):
        out = {"status":status,"passed":passed,"executed":executed,"stage":stage,
               "deadline_seconds":deadline_seconds,
               "elapsed_seconds":time.perf_counter()-started,"cleanup":cleanup}
        out.update(extra); return _bind(out)
    try:
        awaitable = checker()
    except Exception as exc:
        return receipt("error", False, False, "not_required",
                       error=type(exc).__name__ if type(exc).__module__=="builtins" else "checker_failed")
    if not asyncio.iscoroutine(awaitable):
        return receipt("invalid", False, False, "not_required")
    task = asyncio.ensure_future(awaitable)
    done, _ = await asyncio.wait({task}, timeout=float(deadline_seconds))
    if task not in done:
        task.cancel()
        grace = min(0.1, float(deadline_seconds))
        await asyncio.wait({task}, timeout=grace)
        return receipt("timeout", False, False,
                       "cancelled" if task.done() else "cancel_requested")
    try:
        result = task.result()
    except asyncio.CancelledError:
        return receipt("error", False, False, "not_required", error="CancelledError")
    except Exception as exc:
        return receipt("error", False, False, "not_required",
                       error=type(exc).__name__ if type(exc).__module__=="builtins" else "checker_failed")
    if type(result) is dict:
        try:
            result_map = dict(result.items())
        except Exception:
            return receipt("error", False, False, "not_required", error="checker_failed")
        passed = result_map.get("passed") is True
        safe = _json_safe(result_map)
    else:
        passed = result is True
        safe = _json_safe(result)
    return receipt("passed" if passed else "failed", passed, True,
                   "not_required", result=safe)

def battery_verdict(receipts):
    if type(receipts) is not list:
        rows = [None]
    else:
        try:
            rows = []
            for row in receipts:
                rows.append(row)
                if len(rows) > 1000:
                    rows = [None]; break
        except Exception:
            rows = [None]
    executed = 0; failed = 0; seen = set()
    for row in rows:
        if type(row) is not dict:
            failed += 1; continue
        row = dict(row)
        status = row.get("status"); passed = row.get("passed")
        payload = json.dumps({k: row.get(k) for k in ("status","passed","executed","stage")}, sort_keys=True)
        bound = hmac.compare_digest(str(row.get("binding") or ""),
            hmac.new(_TOKEN.encode(), payload.encode(), hashlib.sha256).hexdigest())
        consistent = (bound and row.get("executed") is True and
                      ((status == "passed" and passed is True) or
                       (status == "failed" and passed is False)))
        key = (row.get("stage"), row.get("binding"))
        if consistent and key in seen:
            failed += 1
        elif consistent:
            seen.add(key)
            executed += 1
            if passed is not True:
                failed += 1
        else:
            failed += 1
    all_passed = executed > 0 and failed == 0
    return {"executed_count":executed,"failed_count":failed,
            "all_passed":all_passed,"verified":all_passed}
