"""Actual worker non-read reply safety and original final binding."""
import asyncio
import json
from types import SimpleNamespace
import httpx
import pytest
from friday.voice.owner_session import VoiceOwnerSessionRegistry
from friday.voice.owner_voice_reader import OwnerVoiceReader

KEY="synthetic-worker-key-1234567890abcdef"
MESSAGE="What is my Stratex balance?"

@pytest.mark.asyncio
@pytest.mark.parametrize("disposition,meta,allowed",[
 ("read",{},True),("unavailable",{"success":False,"agent_results":{}},True),
 ("clarify",{"success":False,"agent_results":{}},True),
 ("action",{"success":True,"agent_results":{}},False),
 ("action",{"success":False,"agent_results":{"unsafe":True}},False),
 ("unknown",{"success":False,"agent_results":{}},False),
])
async def test_signed_worker_relays_read_or_explicit_no_result_only(disposition,meta,allowed):
 registry=VoiceOwnerSessionRegistry()
 issued=registry.issue(KEY,owner_key_verified=True)
 peer=SimpleNamespace(identity=issued["identity"],sid="PA_fixture",metadata=issued["metadata"])
 room=SimpleNamespace(name=issued["room"],remote_participants={peer.identity:peer})
 session=object()
 async def handler(req):
    body=json.loads(req.content)
    assert body["message"]==MESSAGE
    registry.consume(KEY,req.headers["x-friday-voice-proof"],message=MESSAGE)
    return httpx.Response(200,json={"reply":"fixture result or explicit unavailability",
        "metadata":{"semantic_disposition":disposition,"read_only":True,"action_authorized":False,**meta}})
 async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
    reader=OwnerVoiceReader(room,lambda:session,lambda:None,key=KEY,client=client)
    try:
       reader.capture_final(MESSAGE,1,session)
       result=await reader.execute(MESSAGE,session)
       assert ("fixture result" in result)==allowed
       assert "not verified" in await reader.execute(MESSAGE,session)
    finally:
       reader.close()
