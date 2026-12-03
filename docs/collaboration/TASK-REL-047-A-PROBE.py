"""TASK-REL-047-A live probes (FRIDAY-Server, Inference gateway :8001).

Runs ON the server via bridge run_shell. Reads INFERENCE_API_KEY from the
deployed Inference .env inside this process only; the key is never printed,
logged, or written to any file. Prints a compact summary to stdout and the
full JSON record to /tmp/rel047a_results.json (read back via bridge read_text).

Probes (all real requests against the live gateway):
  C control: small prompt, model openai/gpt-oss-120b (Groq) -> expect Groq serve.
  A Groq guard: ~30k-char prompt, same model -> est tokens >> 7000, expect a
    non-Groq provider and fallback_reason groq_prompt_over_limit on the receipt.
  B NVIDIA rung: POST /v1/astra/reason (mode deliberative) -> system_architect
    primary is nvidia/nemotron-3-super-120b-a12b, so the request reaches the
    NVIDIA rung -> expect active refusal (disabled-rung decision) and a
    non-NVIDIA provider serving, receipt fallback_reason provider_disabled.
"""
import hashlib
import json
import random
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8001"
OUT = "/tmp/rel047a_results.json"
RECORD: dict = {"probes": {}, "started_at": datetime.now(timezone.utc).isoformat()}


def load_key() -> str:
    with open("/opt/friday_universe/Inference/.env", encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if s.startswith("INFERENCE_API_KEY="):
                v = s.split("=", 1)[1].strip().strip('"').strip("'")
                if v:
                    return v
    raise SystemExit("INFERENCE_API_KEY not found in deployed .env")


KEY = load_key()


def call(method: str, path: str, body=None, timeout: int = 150):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(
        BASE + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json", "X-INFERENCE-API-KEY": KEY},
    )
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            raw = resp.read()
            return resp.status, raw, round(time.monotonic() - t0, 2)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), round(time.monotonic() - t0, 2)


def public_get(path: str):
    with urllib.request.urlopen(BASE + path, timeout=20) as resp:
        return json.loads(resp.read())


def big_prompt() -> str:
    """~30k chars of seeded, non-repeating prose (no verbatim 120-char block
    repeats, so the gateway's token compression cannot dedupe it away)."""
    random.seed(47)
    words = (
        "harbour ledger orchard signal meadow lantern copper valley marble "
        "compass anchor willow granite summit passage beacon harvest timber "
        "crystal falcon river stone bridge garden market voyage lantern "
        "silver autumn winter spring summer copper iron bronze marble "
        "orchard vineyard quarry fountain terrace courtyard balcony "
        "merchant sailor carpenter weaver potter blacksmith miller baker "
        "harvest festival lantern parade market square cobbled lane "
        "northern southern eastern western coastal inland mountain "
        "morning evening midnight dawn dusk twilight ember ash smoke "
        "thunder rainfall snowfall breeze gale storm calm tide current "
        "voyage anchor harbour lighthouse beacon signal drum bell tower "
        "ledger ink parchment quill seal stamp archive record chronicle"
    ).split()
    paras = []
    for _ in range(48):
        sents = []
        for _ in range(5):
            n = random.randint(14, 22)
            sent = " ".join(random.choice(words) for _ in range(n))
            sents.append(sent[0].upper() + sent[1:] + ".")
        paras.append(" ".join(sents))
    return (
        "Summarise the following passage in one sentence, then stop:\n\n"
        + "\n\n".join(paras)
    )


def est_tokens(chars: int) -> int:
    # Gateway estimator (TASK-INF-021): chars * 5 // 13 over messages + system.
    return max(1, chars * 5 // 13)


def summarise(name: str, status: int, raw: bytes, secs: float):
    body = json.loads(raw.decode("utf-8", "replace")) if raw else {}
    RECORD["probes"][name] = {
        "http_status": status,
        "latency_s": secs,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "body": body,
    }
    prov = body.get("provenance") or {}
    print(
        f"[{name}] http={status} secs={secs} sha256={hashlib.sha256(raw).hexdigest()[:16]} "
        f"model={body.get('model') or body.get('model_used')} "
        f"served_by={prov.get('served_by_provider') or body.get('provider_used')} "
        f"served_model={prov.get('served_by_model') or body.get('model_used')} "
        f"fallback_reason={prov.get('fallback_reason') or body.get('fallback_reason')}",
        flush=True,
    )
    content = ""
    try:
        content = body["choices"][0]["message"]["content"]
    except Exception:
        content = body.get("synthesis", "")
    print(f"[{name}] content[:200]={content[:200]!r}", flush=True)


def main():
    before = public_get("/status")
    RECORD["status_before"] = before
    print(
        "status_before receipt_counts=",
        before.get("routing", {}).get("receipt_counts"),
        " newest_receipt_at=",
        (before.get("routing", {}).get("recent_receipts") or [{}])[0].get("observed_at"),
        flush=True,
    )

    # Probe C: control, small prompt, Groq model.
    st, raw, secs = call(
        "POST",
        "/v1/chat/completions",
        {"model": "openai/gpt-oss-120b",
         "messages": [{"role": "user",
                       "content": "What is 48291 + 17365? Answer with just the number and one short sentence. Probe tag 7Q3Z."}],
         "max_tokens": 60, "temperature": 0.0, "stream": False},
    )
    summarise("C_control_small_groq", st, raw, secs)

    # Probe A: oversized prompt, Groq model.
    prompt = big_prompt()
    chars = len(prompt)
    print(f"[A] prompt_chars={chars} est_tokens_no_wrapper={est_tokens(chars)} (guard=7000)", flush=True)
    RECORD["probes"]["A_prompt_chars"] = chars
    RECORD["probes"]["A_prompt_est_tokens"] = est_tokens(chars)
    st, raw, secs = call(
        "POST",
        "/v1/chat/completions",
        {"model": "openai/gpt-oss-120b",
         "messages": [{"role": "user", "content": prompt}],
         "max_tokens": 60, "temperature": 0.0, "stream": False},
    )
    summarise("A_large_groq_guard", st, raw, secs)

    # Probe B: NVIDIA rung via /v1/astra/reason (system_architect primary is nvidia).
    st, raw, secs = call(
        "POST",
        "/v1/astra/reason",
        {"prompt": "In one sentence, what is the single most important trade-off when choosing a message queue for a small team? Probe tag 7Q3Z.",
         "mode": "deliberative", "caller": "rel047a-probe"},
    )
    summarise("B_nvidia_rung", st, raw, secs)

    after = public_get("/status")
    RECORD["status_after"] = after
    print("status_after receipt_counts=",
          after.get("routing", {}).get("receipt_counts"), flush=True)
    print("=== receipts after probes (newest first) ===", flush=True)
    for r in (after.get("routing", {}).get("recent_receipts") or [])[:6]:
        print(json.dumps(r), flush=True)
    RECORD["finished_at"] = datetime.now(timezone.utc).isoformat()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(RECORD, f, indent=2)
    print(f"wrote {OUT}", flush=True)


if __name__ == "__main__":
    main()
