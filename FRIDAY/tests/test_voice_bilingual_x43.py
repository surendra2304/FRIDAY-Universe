"""Offline regression coverage for LiveKit task dispatch and speech delivery."""

import asyncio
import json
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from friday.voice import brain_bridge, livekit_worker as worker


def test_code_switched_memory_waits_for_actual_value(monkeypatch):
    monkeypatch.setattr(brain_bridge, "FRAGMENT_SETTLE_S", 0)
    sent, records = [], []
    request = "Remember that my project name is వెన్నెల"
    reply = "ప్రాజెక్ట్ పేరు వెన్నెల అని గుర్తుపెట్టుకున్నాను."

    def brain(req):
        sent.append(json.loads(req.content))
        return httpx.Response(200, json={"reply": reply})

    async def run():
        turn = ("Remember that my project name is", 1)
        async with httpx.AsyncClient(transport=httpx.MockTransport(brain)) as client:
            bridge = brain_bridge.VoiceBrainBridge(
                client=client, result_observer=records.append,
                turn_transcript_provider=lambda: turn,
            )
            assert (await bridge.execute(request))["state"] == "refused"
            assert not sent
            turn = ("Remember that my project name is, వెన్నెల.", 2)
            assert (await bridge.execute(request))["state"] == "answered"

    asyncio.run(run())
    assert sent == [{"message": request}]
    record = records[-1]
    now = record["ts"] + worker._DELIVERY_GRACE_S + 1
    assert worker._delivery_action(record, [], now) == "fire"
    assert worker._delivery_action(record, [reply], now) == "own-verbalized"
    record["fired_ts"] = now
    assert worker._delivery_action(
        record, ["ప్రాజెక్ట్ పేరు వెన్నెల", "అని గుర్తుపెట్టుకున్నాను!"], now
    ) == "verified"


def test_same_english_label_and_id_do_not_verify_opposite_outcome():
    record = dict(ts=1, state="failed", spoken_reply="Render 4382 పూర్తి కాలేదు.")
    now = 2 + worker._DELIVERY_GRACE_S
    wrong = ["Render 4382 పూర్తయింది."]
    assert worker._delivery_action(record, wrong, now) == "fire"
    record["fired_ts"] = now
    assert worker._delivery_action(record, wrong, now) == "mismatch"
    assert worker._delivery_action(record, ["render 4382 పూర్తి కాలేదు"], now) == "verified"


def test_delivery_does_not_skip_negation_or_changed_numbers():
    from friday.voice.livekit_worker import _spoken_matches_settled as matches

    assert matches("I did send it", ["I did um send it"])
    assert not matches("I did send it", ["I did not send it"])
    assert not matches("రేపు 5 గంటలకు", ["రేపు 6 కాదు 5 గంటలకు"])


def test_shared_receipt_cannot_override_failed_action():
    from friday.voice.livekit_worker import _result_verbalized as heard

    assert not heard("I sent reminder 1234", ["I couldn't send reminder 1234"])
    assert not heard("I did not send reminder 1234", ["I sent reminder 1234"])
    assert heard("I sent reminder 1234", ["Reminder 1234 was sent"])


def test_never_sent_is_still_a_negative_action():
    from friday.voice.livekit_worker import _result_verbalized as heard

    assert not heard("I sent reminder 1234", ["I never sent reminder 1234"])
