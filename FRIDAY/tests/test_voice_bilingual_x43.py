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


def test_numbers_must_match_even_when_the_rest_of_the_phrase_matches():
    grounded = brain_bridge._payload_grounded
    assert not grounded("5", "25")
    assert not grounded("my meeting time is 5:30 PM", "my meeting time is 5:30 AM")
    assert not grounded("my room number is 17", "my room number is 71")
    assert not grounded("my rent is 5200", "my rent is 52.00")
    assert not grounded("budget 50 and limit 20", "budget 20 and limit 50")
    assert grounded("my birthday is March 3", "my bday is March 3rd")
    assert grounded("నా గది ౧౭", "నా గది 17")


def test_wrong_telugu_room_number_never_reaches_memory(monkeypatch):
    monkeypatch.setattr(brain_bridge, "FRAGMENT_SETTLE_S", 0)
    sent = []

    def brain(req):
        sent.append(req)
        return httpx.Response(200, json={"reply": "Saved"})

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(brain)) as client:
            bridge = brain_bridge.VoiceBrainBridge(
                client=client, turn_transcript_provider=lambda: ("Remember that నా గది ౧౭", 1),
            )
            wrong = await bridge.execute("Remember that నా గది 71")
            assert wrong["state"] == "refused"
            assert not sent
            correct = await bridge.execute("Remember that నా గది 17")
            assert correct["state"] == "answered"
            assert len(sent) == 1

    asyncio.run(run())


def test_disappearing_transcript_does_not_approve_known_mismatch(monkeypatch):
    monkeypatch.setattr(brain_bridge, "FRAGMENT_SETTLE_S", .5)
    snapshots = iter([("Remember that నా గది 17", 1), None])
    sent = []

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(sent.append)) as client:
            bridge = brain_bridge.VoiceBrainBridge(
                client=client, turn_transcript_provider=lambda: next(snapshots),
            )
            result = await bridge.execute("Remember that నా గది 71")
            assert result["state"] == "refused"
            assert not sent

    asyncio.run(run())


def test_memory_checks_spoken_numbers_and_separated_signs():
    grounded = brain_bridge._payload_grounded
    assert brain_bridge._remember_fact_payload("Remember this for me: -5 degrees") == "-5 degrees"
    assert grounded("meeting time twenty-five", "meeting time twenty five")
    assert not grounded("meeting time five", "meeting time six")
    assert not grounded("meeting time twenty five", "meeting time twenty six")
    assert not grounded("temperature 5", "temperature - 5")
    assert not grounded("temperature +5", "temperature −5")
    assert not grounded("temperature five", "temperature minus five")
    assert grounded("temperature -5", "temperature − ౫")
    assert grounded("temperature 5", "temperature five")


def test_contradictions_require_correction_and_fail_verification():
    for settled, spoken in (
        ("Sent reminder 1234", "Never sent reminder 1234"),
        ("I did not send reminder 1234", "I sent reminder 1234"),
        ("Balance -500", "Balance +500"),
        ("Balance -500", "Balance 500"),
        ("Meeting time five", "Meeting time six"),
        ("Reminder 1234 at 5 PM", "Reminder 1234 at 5 AM"),
    ):
        record = dict(ts=1, state="answered", spoken_reply=settled)
        now = 2 + worker._DELIVERY_GRACE_S
        assert worker._delivery_action(record, [spoken], now) == "fire"
        record["fired_ts"] = now
        assert worker._delivery_action(record, [spoken], now) == "mismatch"
        assert worker._delivery_action(record, [settled], now) == "verified"


def test_telugu_signs_and_teens_must_survive_memory_dispatch():
    from friday.voice.transcript_tokens import numeric_values
    grounded = brain_bridge._payload_grounded
    assert not grounded("temperature 5", "temperature మైనస్ ౫")
    assert not grounded("temperature 5", "temperature ప్లస్ ఐదు")
    assert grounded("temperature -5", "temperature మైనస్ ఐదు")
    assert not grounded("room number", "room number పదిహేను")
    assert numeric_values("మైనస్ పదకొండు ప్లస్ పన్నెండు") == ["-11", "+12"]
    assert numeric_values("మైనస్ ఐదు వందలు") != numeric_values("-5")
    assert numeric_values("పదిహేను నిమిషాలు") == ["15"]
