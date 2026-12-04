#!/usr/bin/env python3
"""TASK-P22-704 integration run 7 — chat driver, ON FRIDAY-Server (S3).

Sends three real requests to live FRIDAY via loopback POST /api/chat
(keyless on loopback per the D-023 gate; no credential used or printed).
Saves each full raw response to /tmp/p22704_chat_response{,2,3}.json and
prints sent/received UTC timestamps + HTTP status + wall time.
Method: series B run 8 (TASK-P22-711, PR #3704 MERGED) verbatim phrasings.
"""
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:10000"
OUT = ["/tmp/p22704_chat_response.json",
       "/tmp/p22704_chat_response2.json",
       "/tmp/p22704_chat_response3.json"]

REQUESTS = [
    "What do you remember about the FRIDAY-to-Inference-to-Memora "
    "integration runs in FRIDAY Universe, and what is the latest news "
    "about SpaceX Starship's most recent test flight?",
    "What is the latest news about SpaceX Starship's most recent test "
    "flight? Research it live and give me a short sourced summary of "
    "what happened, when it flew, and what it means for the program.",
    "Research the latest news about SpaceX Starship's most recent test "
    "flight and report back with sources and links.",
]


def send(i, message):
    sent = datetime.now(timezone.utc)
    body = json.dumps({"message": message}).encode()
    req = urllib.request.Request(
        BASE + "/api/chat", data=body,
        headers={"Content-Type": "application/json"}, method="POST")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            raw = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        status = e.code
    wall = round(time.time() - t0, 2)
    received = datetime.now(timezone.utc)
    rec = {"request": i + 1, "message": message,
           "sent_utc": sent.strftime("%Y-%m-%dT%H:%M:%S.") + f"{sent.microsecond // 1000:03d}Z",
           "received_utc": received.strftime("%Y-%m-%dT%H:%M:%S.") + f"{received.microsecond // 1000:03d}Z",
           "http_status": status, "wall_seconds": wall,
           "response": json.loads(raw) if raw else {}}
    with open(OUT[i], "w") as f:
        json.dump(rec, f, indent=2)
    resp = rec["response"]
    reply = resp.get("reply", "") if isinstance(resp, dict) else ""
    meta = resp.get("metadata", {}) if isinstance(resp, dict) else {}
    print(f"REQ {i + 1}: sent {rec['sent_utc']} received {rec['received_utc']} "
          f"http={status} wall={wall}s reply_bytes={len(reply)}", flush=True)
    print(f"REQ {i + 1} metadata: {json.dumps(meta)[:800]}", flush=True)
    print(f"REQ {i + 1} reply head: {reply[:300]!r}", flush=True)
    return rec


def main():
    for i, msg in enumerate(REQUESTS):
        send(i, msg)
        if i < 2:
            time.sleep(5)
    print("ALL THREE REQUESTS DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
