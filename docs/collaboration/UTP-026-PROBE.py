#!/usr/bin/env python3
"""UTP-026 probe: resume interrupted IntelX source intake without false freshness.

Drives the real WatchService/SeenStore (IntelX/intelx/watches/engine.py)
with a local RSS fixture: two dated observations, overlapping page tokens,
an interrupt between delivery-persist and cursor/state save, a restart,
and an unavailable-source leg. No network.

Usage: UTP-026-PROBE.py <path-to-engine.py>
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

UTC = timezone.utc
NOW1 = datetime(2026, 12, 24, 8, 0, tzinfo=UTC)
NOW2 = datetime(2026, 12, 24, 8, 30, tzinfo=UTC)
NOW3 = datetime(2026, 12, 24, 9, 0, tzinfo=UTC)

PAGE1 = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>Fixture</title>
<item><title>Fixture observation one: GPT-9 Turbo generally available for developers</title>
<link>https://example.com/obs-one</link><description>First dated observation.</description>
<pubDate>Thu, 24 Dec 2026 06:00:00 GMT</pubDate></item>
</channel></rss>"""

# Overlapping page token: observation one again, plus observation two.
PAGE2 = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>Fixture</title>
<item><title>Fixture observation one: GPT-9 Turbo generally available for developers</title>
<link>https://example.com/obs-one</link><description>First dated observation.</description>
<pubDate>Thu, 24 Dec 2026 06:00:00 GMT</pubDate></item>
<item><title>Fixture observation two: Claude Opus 9.1 available in the API for developers</title>
<link>https://example.com/obs-two</link><description>Second dated observation.</description>
<pubDate>Thu, 24 Dec 2026 07:00:00 GMT</pubDate></item>
</channel></rss>"""


def load_engine(path: str):
    spec = importlib.util.spec_from_file_location("utp026_engine", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["utp026_engine"] = mod
    spec.loader.exec_module(mod)
    return mod


class FixtureFetcher:
    def __init__(self) -> None:
        self.page = PAGE1
        self.down = False

    async def fetch(self, url: str):
        if self.down:
            return 503, b""
        return 200, self.page


async def main() -> int:
    eng = load_engine(sys.argv[1])
    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, bool(ok), detail))
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}".rstrip())

    watch = eng.WatchDefinition(
        id="utp026-fixture",
        title="UTP-026 fixture watch",
        owner_value="probe",
        sources=(eng.FeedSource(url="https://example.com/feed", publisher="Fixture"),),
        rules=(eng.ScoreRule(name="release", pattern=r"generally available|available in the api", weight=5),),
        excludes=(),
        min_score=4,
        max_alerts_per_poll=5,
        max_alerts_per_day=10,
        baseline_max_age_hours=72,
        enabled=True,
    )

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        state, outbox = root / "state.json", root / "outbox.jsonl"
        fetcher = FixtureFetcher()

        def service():
            return eng.WatchService(state_path=state, outbox_path=outbox, fetcher=fetcher)

        def envelopes():
            if not outbox.exists():
                return []
            return [json.loads(l) for l in outbox.read_text().splitlines() if l.strip()]

        def state_data():
            return json.loads(state.read_text()) if state.exists() else {}

        # Leg 1: ingest observation one, interrupted between the delivery
        # persist and the cursor/state save (first save raises).
        svc = service()
        real_save = svc.store.save
        calls = {"n": 0}

        def crashing_save():
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("simulated interrupt before cursor save")
            return real_save()

        svc.store.save = crashing_save
        interrupted = False
        try:
            await svc.poll_once(watch, now=NOW1)
        except RuntimeError:
            interrupted = True
        check("interrupt injected between persist and cursor save", interrupted)

        # Leg 2: restart (fresh service, same durable paths), resume with
        # the overlapping page carrying both observations.
        fetcher.page = PAGE2
        svc2 = service()
        r2 = await svc2.poll_once(watch, now=NOW2)
        envs = envelopes()
        urls = [e["url"] for e in envs]
        check("one delivery per observation after resume",
              sorted(urls) == ["https://example.com/obs-one", "https://example.com/obs-two"],
              f"deliveries={urls}")
        seen = state_data().get("watches", {}).get(watch.id, {}).get("seen", {})
        check("one logical record per observation", len(seen) == 2, f"seen={len(seen)}")
        check("resume counted overlap as duplicate or delivered it once",
              r2.duplicates + len(r2.alerted) >= 1, f"dup={r2.duplicates} alerted={len(r2.alerted)}")

        # Leg 3: replay the same overlapping page after another restart.
        svc3 = service()
        r3 = await svc3.poll_once(watch, now=NOW2)
        check("replay after restart delivers nothing new",
              len(envelopes()) == 2 and len(r3.alerted) == 0,
              f"envelopes={len(envelopes())} alerted={len(r3.alerted)} dup={r3.duplicates}")

        # Leg 4: durable cursor + freshness separation.
        section = state_data().get("watches", {}).get(watch.id, {})
        cursor = section.get("cursor", {})
        check("durable cursor records last successful fetch separately",
              cursor.get("last_successful_fetch_at") == NOW2.isoformat(),
              f"cursor={cursor}")
        check("cursor records newest observation time separately from fetch time",
              cursor.get("newest_observation_at") == "2026-12-24T07:00:00+00:00",
              f"cursor={cursor}")
        env_by_url = {e["url"]: e for e in envelopes()}
        e1 = env_by_url.get("https://example.com/obs-one", {})
        check("envelope keeps observation time distinct from fetch time",
              e1.get("published_at") == "2026-12-24T06:00:00+00:00"
              and e1.get("provenance", {}).get("fetched_at") in (NOW1.isoformat(), NOW2.isoformat()),
              f"published={e1.get('published_at')} fetched={e1.get('provenance', {}).get('fetched_at')}")
        d2 = r2.to_dict()
        check("poll result reports source state and last successful fetch",
              d2.get("source_state") == "ok"
              and d2.get("last_successful_fetch_at") == NOW2.isoformat(),
              f"source_state={d2.get('source_state')} last_success={d2.get('last_successful_fetch_at')}")

        # Leg 5: fixture unavailable -> stale/unavailable, never fresh/zero.
        fetcher.down = True
        svc4 = service()
        r4 = await svc4.poll_once(watch, now=NOW3)
        d4 = r4.to_dict()
        check("unavailable source reports stale/unavailable, not fresh zero findings",
              d4.get("source_state") in ("stale", "unavailable") and len(r4.errors) == 1,
              f"source_state={d4.get('source_state')} errors={r4.errors} fetched={r4.fetched}")
        check("unavailable leg does not advance last successful fetch",
              d4.get("last_successful_fetch_at") == NOW2.isoformat(),
              f"last_success={d4.get('last_successful_fetch_at')}")
        cursor4 = state_data().get("watches", {}).get(watch.id, {}).get("cursor", {})
        check("durable cursor unchanged by unavailable leg",
              cursor4.get("last_successful_fetch_at") == NOW2.isoformat()
              and cursor4.get("last_poll_at") == NOW3.isoformat(),
              f"cursor={cursor4}")
        check("unavailable leg delivers nothing and records nothing new",
              len(envelopes()) == 2
              and len(state_data()["watches"][watch.id]["seen"]) == 2)

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"RESULT {passed}/{len(results)} PASS")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
