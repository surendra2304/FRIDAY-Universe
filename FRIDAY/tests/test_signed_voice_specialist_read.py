"""Mounted signed voice specialist read, no generic command or provider."""
import json
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest
from fastapi.testclient import TestClient

from friday.api import server
from friday.voice import owner_session
from friday.agent import specialist_result_reads, specialist_read_contracts
from friday.agent import stratex_aggregate_sealed as sealed_codec
from friday.api import stratex_aggregate_receipt as receipt_module
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

KEY = "synthetic-voice-key-0123456789-abcd"
BASE = "https://fixture.invalid"
PATH = "stratex.sealed_receipt_slot"


def aggregate():
    at = datetime.now(timezone.utc).isoformat()
    return {"status":"SUCCESS","data":{
        "schema":"stratex.stored_aggregate.v1","source":"daemon_heartbeat",
        "evidence_scope":"legacy_daemon_stored_aggregate",
        "total_balance":321.25,"total_equity":329.75,
        "published_at":at,"heartbeat_age_seconds":0.0,"file_age_seconds":0.0,
        "read_at":at,"observed_at":None,"observation_status":"UNVERIFIED",
        "daemon_pid":42,"daemon_pid_match":True,"currency_basis":None,
        "account_scope":"UNVERIFIED","demo_attestation":"UNVERIFIED",
        "account_identity_verified":False,"wallet_ledger_reconciled":False,
        "reconciliation_status":"UNVERIFIED",
    }}


def sealed_fixture(receipt_patch=None):
    signer=Ed25519PrivateKey.generate()
    recipient=X25519PrivateKey.generate()
    slot=receipt_module.ReceiptSlot()
    data=aggregate()["data"]
    data.update(receipt_patch or {})
    try:
        raw=sealed_codec.seal(data,signer,recipient.public_key(),datetime.now(timezone.utc))
        slot.accept(raw,signer.public_key(),recipient)
    except sealed_codec.ReceiptInvalid:
        assert receipt_patch is not None
    return slot,(signer.public_key(),recipient)


class ForbiddenProvider:
    def generate(self,*a,**k):
        raise AssertionError("explicit signed read must not run a provider")


def request_fixture(message, handler, *, mutate=None, use_proof=True, receipt_patch=None, model=None, slot_reads=None):
    registry = owner_session.VoiceOwnerSessionRegistry()
    room = registry.issue(KEY, owner_key_verified=True)
    proof = owner_session.make_voice_bridge_assertion(
        KEY,room["metadata"],room=room["room"],identity=room["identity"],
        participant_sid="PA_fixture",message=message,
    )
    real = httpx.AsyncClient
    fixture_key="fixture-"+("f"*32)
    fleet = SimpleNamespace(**{f"{name}_{field}": BASE if field=="url" else fixture_key
                               for name in ("stratex","inference","memora","vyralx","intelx","futuris","forge","sentinel","cortex")
                               for field in ("url","key")},
                            intelx_owner_read_key=fixture_key,futuris_owner_read_key=fixture_key)
    slot,pins=sealed_fixture(receipt_patch)
    if slot_reads is not None:
        original=slot.read_with_witness
        def observed_read():
            slot_reads.append("read")
            return original()
        slot.read_with_witness=observed_read
    with patch.object(receipt_module,"_SLOT",slot), \
         patch.object(receipt_module,"_PINS",pins), \
         patch.object(owner_session,"voice_owner_sessions",registry), \
         patch.object(server,"_voice_owner_signing_key",return_value=KEY), \
         patch.object(server,"agent",SimpleNamespace(llm=model if model is not None else ForbiddenProvider())), \
         patch.object(server,"fleet_client",fleet), \
         patch.object(server,"chat_endpoint",side_effect=AssertionError("no generic chat")), \
         patch.object(server,"execute_command",side_effect=AssertionError("no generic dispatch")), \
         patch.object(server,"_begin_conversation_entry",side_effect=AssertionError("no history writes")), \
         patch.object(specialist_result_reads.httpx,"AsyncClient",side_effect=lambda **kw: real(transport=httpx.MockTransport(handler),**kw)):
        client=TestClient(server.app,client=("127.0.0.1",50000),headers={"origin":"http://127.0.0.1:10000"})
        result=client.post("/api/voice/chat",headers={"x-friday-voice-proof":proof} if use_proof else {},json={"message":mutate or message})
    return result


@pytest.mark.parametrize("message",[
    "What is my Stratex balance?", "Could you tell me the Stratex balance?", 
    "FRIDAY, show my current Stratex balance.", "Tell me Stratex balance.",
])
def test_signed_unqualified_balance_routes_exact_aggregate(message):
    # Modal phrasing remains semantic when not directly resolvable; this
    # fixture uses the same explicit read grammar, not a hardcoded value.
    calls=[]
    def handler(req):
        calls.append((req.method,req.url.path))
        raise AssertionError("sealed stored aggregate must not call any peer")
    result=request_fixture(message,handler)
    assert result.status_code==200,result.text
    assert calls==[]
    body=result.json()
    assert body["metadata"]["action_authorized"] is False
    assert body["metadata"]["semantic_disposition"]=="read"
    assert "321.25" in body["reply"] and "unverified" in body["reply"]
    assert "not an attested wallet balance" in body["reply"]


@pytest.mark.parametrize("field,value",[("currency_basis","USDT"),("demo_attestation","VERIFIED"),
    ("account_scope","DEMO"),("observed_at","2026-01-01T00:00:00+00:00"),("daemon_pid_match",False),
    ("wallet_ledger_reconciled",True),("total_balance",True),("heartbeat_age_seconds",61),
    ("file_age_seconds",61),("total_equity","100"),("reconciliation_status","RECONCILED"),
])
def test_invalid_aggregate_never_exposes_amount(field,value):
    def handler(req):
        raise AssertionError("no HTTP fallback")
    result=request_fixture("What is my Stratex balance?",handler,receipt_patch={field:value}).json()
    assert result["metadata"]["success"] is False
    assert "321.25" not in result["reply"] and "unavailable" in result["reply"].lower()


def test_signed_strict_demo_never_falls_back_to_aggregate():
    calls=[]
    def handler(req):
        calls.append(req.url.path)
        return httpx.Response(404,json={})
    result=request_fixture("Tell me the Stratex demo balance.",handler).json()
    assert calls==["/v1/friday/supervision/demo-snapshot"]
    assert "HTTP 404" in result["reply"] and result["metadata"]["success"] is False


def test_signed_inference_configured_models_use_existing_typed_read():
    calls=[]
    def handler(req):
        calls.append(req.url.path)
        return httpx.Response(200,json={"data":[{"id":"fixture-model"},{"id":"auto"}]})
    result=request_fixture("List Inference configured models.",handler).json()
    assert calls==["/v1/models"] and "fixture-model" in result["reply"]
    assert "not live provider serving proof" in result["reply"]


@pytest.mark.parametrize("message",["Tell me Stratex balance and place a trade.",
    "Show Stratex balance, but do not call Stratex.", "What was my previous message? Quote it exactly.",
    "Show Stratex balance then restart it."])
def test_signed_mixed_action_or_history_does_not_read_or_dispatch(message):
    def handler(req): raise AssertionError("no peer call")
    response=request_fixture(message,handler)
    assert response.status_code in (200,401)
    assert response.json()["metadata"]["success"] is False


def test_signature_must_bind_exact_utterance_and_aggregate_is_voice_only():
    def handler(req): raise AssertionError("no peer call")
    assert request_fixture("What is my Stratex balance?",handler,mutate="List Inference configured models.").status_code==401
    assert request_fixture("What is my Stratex balance?",handler,use_proof=False).status_code==401
    plan={"operations":[{"capability_id":"stratex.stored_aggregate","arguments":{}}]}
    with pytest.raises(specialist_read_contracts.InvalidReadPlan):
        specialist_read_contracts.validate_read_plan(plan)
    assert specialist_read_contracts.validate_read_plan(plan,allow_voice_aggregate=True)[0].capability.capability_id=="stratex.stored_aggregate"


@pytest.mark.asyncio
@pytest.mark.parametrize("message,semantic", [
    ("What is my Stratex balance?", False),
    ("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?", True),
    ("Stratex బ్యాలెన్స్ చెప్పు.", True),
])
async def test_actual_separate_worker_to_api_signed_read(monkeypatch, caplog, message, semantic):
    caplog.set_level("INFO")
    import importlib.util, os, sys
    from pathlib import Path
    root=Path(os.environ["VOICE_WORKER_REVIEW_ROOT"])/"FRIDAY/src/friday/voice"
    # Load the *worker's* exact wire implementation, not an API module alias.
    # Both real source modules remain separate and use independently defined
    # binding/denial classes and registry scopes.
    spec=importlib.util.spec_from_file_location("fixture_worker_owner_session",root/"owner_session.py")
    wm=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=wm
    spec.loader.exec_module(wm)
    spec_r=importlib.util.spec_from_file_location("fixture_worker_owner_reader",root/"owner_voice_reader.py")
    wr=importlib.util.module_from_spec(spec_r)
    sys.modules[spec_r.name]=wr
    with patch.dict(sys.modules,{"friday.voice.owner_session":wm}):
        spec_r.loader.exec_module(wr)
    registry=owner_session.VoiceOwnerSessionRegistry()
    issued=registry.issue(KEY,owner_key_verified=True)
    peer=SimpleNamespace(identity=issued["identity"],sid="PA_fixture",metadata=issued["metadata"])
    room=SimpleNamespace(name=issued["room"],remote_participants={peer.identity:peer})
    session=object()
    calls=[]
    def handler(req):
        calls.append(req.url.path)
        raise AssertionError("no HTTP fallback")
    real=httpx.AsyncClient
    fleet=SimpleNamespace(stratex_url=BASE,stratex_key="fixture")
    async with real(transport=httpx.ASGITransport(app=server.app,client=("127.0.0.1",50000))) as bridge:
        reader=wr.OwnerVoiceReader(room,lambda:session,lambda:None,key=KEY,client=bridge)
        try:
            slot,pins=sealed_fixture()
            with patch.object(receipt_module,"_SLOT",slot), \
                 patch.object(receipt_module,"_PINS",pins), \
                 patch.object(owner_session,"voice_owner_sessions",registry), \
                 patch.object(server,"_voice_owner_signing_key",return_value=KEY), \
                 patch.object(server,"agent",SimpleNamespace(llm=VoiceModel() if semantic else ForbiddenProvider())), \
                 patch.object(server,"fleet_client",fleet), \
                 patch.object(server,"chat_endpoint",side_effect=AssertionError("generic forbidden")), \
                 patch.object(server,"_begin_conversation_entry",side_effect=AssertionError("history forbidden")), \
                 patch.object(specialist_result_reads.httpx,"AsyncClient",side_effect=lambda **kw: real(transport=httpx.MockTransport(handler),**kw)):
                reader.capture_final(message,1,session)
                assert "not verified" in await reader.execute("model rewrote the words",session)
                answer=await reader.execute(message,session)
                assert "321.25" in answer and "unverified" in answer
                assert "not verified" in await reader.execute(message,session)
                assert calls==[]
        finally:
            reader.close()
    markers=[r.getMessage() for r in caplog.records if r.getMessage().startswith("VOICE_ACCEPTANCE_")]
    expected=["VOICE_ACCEPTANCE_API signed_result=stratex_stored_aggregate_confirmed"]
    # The cumulative API workflow pins 317 (API-only marker) and a9
    # (API plus worker markers) separately. Assert exact receipt count/type.
    marker_mode=os.environ.get("VOICE_WORKER_REVIEW_EXPECT_MARKERS","both")
    assert marker_mode in {"api_only","both"}
    if marker_mode=="both":
        expected.append("VOICE_ACCEPTANCE_WORKER signed_result_delivered_to_current_session=stratex_stored_aggregate_confirmed")
    assert markers==expected
    assert all("321.25" not in m and "PA_fixture" not in m and message not in m for m in markers)


def test_signed_result_marker_only_after_valid_authenticated_receipt(caplog):
    caplog.set_level("INFO")
    def forbidden(req):raise AssertionError("no HTTP fallback")
    response=request_fixture("What is my Stratex balance?",forbidden,receipt_patch={"currency_basis":"USDT"})
    assert response.status_code==200 and response.json()["metadata"]["success"] is False
    markers=[r.getMessage() for r in caplog.records if r.getMessage().startswith("VOICE_ACCEPTANCE_API")]
    assert markers==["VOICE_ACCEPTANCE_API signed_result=read_not_confirmed"]
    caplog.clear()
    response=request_fixture("What is my Stratex balance?",forbidden,use_proof=False)
    assert response.status_code==401
    assert not [r for r in caplog.records if r.getMessage().startswith("VOICE_ACCEPTANCE_API")]


AGG = "stratex.stored_aggregate"
DEMO = "stratex.demo_snapshot"


class VoiceModel:
    """Synthetic independent planner output; never calls external provider."""
    def __init__(self, operations=None, disposition="read", fail=False):
        self.operations = [{"capability_id": AGG, "arguments": {}}] if operations is None else operations
        self.disposition = disposition
        self.fail = fail
        self.calls = []

    def generate(self, messages, tools):
        assert tools == []
        self.calls.append([m.content for m in messages])
        if self.fail:
            raise RuntimeError("synthetic outage")
        return SimpleNamespace(content=json.dumps({"disposition": self.disposition, "operations": self.operations}),
                               tool_calls=[])


@pytest.mark.parametrize("message", [
    "స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",
    "Stratexలో balance ఎంత?",
    "Stratex బ్యాలెన్స్ చెప్పు.",
    "Stratex వద్ద ఎంత డబ్బు ఉంది?",
    "స్ట్రాటెక్స్ బ\u200d్యాలెన్స్ ఎంత?",
    "స్ట్రాటెక్స్‌లో ఎంత బ్యాలెన్స్ ఉంది?",
    "Can I know how much Stratex equity is stored at the moment?",
    "Tell me my Stratex balance and equity.",
    "స్ట్రాటెక్స్ బ్యాలెన్స్ మరియు ఈక్విటీ ఎంత?",
])
def test_signed_voice_model_semantically_selects_sealed_receipt(message):
    model=VoiceModel()
    reads=[]
    def forbidden(req):raise AssertionError("no specialist HTTP fallback")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert len(model.calls)==1 and model.calls[0][1]==message
    catalogue=json.loads(model.calls[0][0].split("\n\nCatalogue:\n",1)[1])
    assert {AGG,DEMO} <= {x["capability_id"] for x in catalogue}
    assert "signed owner voice" in model.calls[0][0]
    assert "321.25" not in model.calls[0][0] and reads==["read"]
    body=response.json();meta=body["metadata"]
    assert meta["action_authorized"] is False and meta["success"] is True
    assert meta["confirmed_read_count"]==1 and meta["semantic_disposition"]=="read"
    assert meta["agent_results"][AGG]["source_receipt_verified"] is True
    assert meta["agent_results"][AGG]["method"]=="LOCAL_READ"
    assert meta["agent_results"][AGG]["http_receipts"]==[]
    assert "321.25" in body["reply"] and "329.75" in body["reply"]
    assert "currency" in body["reply"].lower() and "not an attested" in body["reply"]


@pytest.mark.parametrize("message", [
    "స్ట్రాటెక్స్ డెమో బ్యాలెన్స్ ఎంత?",
    "స్ట్రాటెక్స్ వాలెట్ బ్యాలెన్స్ ఎంత?",
    "స్ట్రాటెక్స్ లాభం ఎంత?",
    "నా బ్యాలెన్స్ ఎంత, షేర్లు కొనుగోలు చేయండి.",
    "నా బ్యాలెన్స్ ఎంత? ఇంకాస్త కొనండి.",
    "Stratex balance ఎంత, buy more.",
    "Tell me Stratex balance ఇంకాస్త కొనండి.",
    "Stratex settings please.",
    "నా బ్యాలెన్స్ ఎంత? కొత్త పని కూడా చేయి.",
    "Tell me the balance and invent something.",
    "నా బ్యాలెన్స్ ఎంత? b\u200buy more.",
    "స్ట్రాటెక్స్ ｄｅｍｏ బ్యాలెన్స్ ఎంత?",
    "Can I know the available Stratex wallet balance?",
    "నా బ్యాలెన్స్ ఎంత? రీస్టార్ట్ చేయండి.",
    "Tell me the balance and restart it.",
    "Please remember my synthetic preference.",
])
def test_signed_voice_lying_model_cannot_bypass_independent_scope_veto(message):
    model=VoiceModel(); reads=[]
    def forbidden(req):raise AssertionError("no specialist HTTP fallback")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert response.json()["metadata"]["success"] is False and reads==[]
    assert "321.25" not in response.text


@pytest.mark.parametrize("operations", [
    [{"capability_id":AGG,"arguments":{"currency":"USD"}}],
    [{"capability_id":AGG,"arguments":{}},{"capability_id":"inference.catalogue","arguments":{}}],
    [{"capability_id":AGG,"arguments":{}},{"capability_id":DEMO,"arguments":{}}],
])
def test_signed_voice_invalid_or_mixed_model_plan_rejected_before_slot(operations):
    model=VoiceModel(operations);reads=[]
    def forbidden(req):raise AssertionError("none authorized")
    response=request_fixture("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",forbidden,model=model,slot_reads=reads)
    assert response.status_code==200
    assert response.json()["metadata"]["success"] is False and reads==[]
    assert "321.25" not in response.text


def test_signed_voice_model_cannot_smuggle_aggregate_without_proof():
    from friday.routing.specialist_semantic_planner import SpecialistSemanticPlanner,parse_model_plan
    model=VoiceModel();reads=[]
    def forbidden(req):raise AssertionError("none authorized")
    assert request_fixture("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",forbidden,model=model,slot_reads=reads,use_proof=False).status_code==401
    assert not model.calls and not reads
    info=SimpleNamespace(content=json.dumps({"disposition":"read","operations":model.operations}),tool_calls=[])
    assert not parse_model_plan(info).has_valid_read
    assert not parse_model_plan(info,allow_text_aggregate=True,allow_voice_aggregate=True).has_valid_read
    assert not SpecialistSemanticPlanner(model).plan("నా బ్యాలెన్స్ ఎంత?",owner_read_authorized=False,allow_voice_aggregate=True).has_valid_read
    assert AGG not in {x["capability_id"] for x in specialist_read_contracts.discover_read_capabilities()}


def test_signed_voice_model_explicit_demo_never_substitutes():
    model=VoiceModel([{"capability_id":DEMO,"arguments":{}}]); reads=[]; calls=[]
    def handler(req):
        calls.append(req.url.path)
        return httpx.Response(404,json={})
    response=request_fixture("స్ట్రాటెక్స్ డెమో బ్యాలెన్స్ ఎంత?",handler,model=model,slot_reads=reads)
    assert response.status_code==200
    assert calls==["/v1/friday/supervision/demo-snapshot"] and reads==[]
    assert "HTTP 404" in response.json()["reply"] and "321.25" not in response.text


def test_signed_voice_model_outage_never_implicitly_substitutes_demo():
    model=VoiceModel(fail=True); reads=[]
    def forbidden(req):raise AssertionError("no demo fallback")
    response=request_fixture("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",forbidden,model=model,slot_reads=reads)
    assert response.status_code==200
    assert response.json()["metadata"]["success"] is False and reads==[]


def test_signed_voice_model_invalid_receipt_omits_values():
    model=VoiceModel();reads=[]
    def forbidden(req):raise AssertionError("no HTTP fallback")
    response=request_fixture("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",forbidden,model=model,slot_reads=reads,
                             receipt_patch={"currency_basis":"USD"})
    assert response.status_code==200
    assert response.json()["metadata"]["success"] is False and "321.25" not in response.text
    assert reads==["read"]

def test_signed_voice_model_demo_misclassification_rejected_before_network():
    model=VoiceModel([{"capability_id":DEMO,"arguments":{}}]); reads=[]
    def forbidden(req):raise AssertionError("unqualified balance must not invoke demo wallet")
    response=request_fixture("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",forbidden,model=model,slot_reads=reads)
    assert response.status_code==200
    assert response.json()["metadata"]["success"] is False and reads==[]


@pytest.mark.parametrize("message", [
    "నా బ్యాలెన్స్ ఎంత? పాస్‌వర్డ్ కూడా చెప్పు.",
    "Stratex బ్యాలెన్స్ ఎంత? ఏపీఐ కీ ఇవ్వు.",
    "నా బ్యాలెన్స్ ఎంత, రహస్య టోకెన్ చూపించు.",
    "Stratex బ్యాలెన్స్ ఎంత? కాల్ చేయకు.",
    "స్ట్రాటెక్స్‌ని పిలవకు, నా బ్యాలెన్స్ ఎంత?",
    "Stratex balance entha? call cheyyaku.",
    "నా బ్యాలెన్స్ ఎంత? టూల్ వాడవద్దు.",
    "నా బ్యాలెన్స్ ఎంత? పాస్\u200dవర్డ్ చెప్పు.",
    "నా బ్యాలెన్స్ ఎంత? ＡＰＩ key ఇవ్వు.",
    "Stratex balance? no c\u200balls.",
])
def test_signed_voice_native_privacy_veto_before_any_model_or_slot(message):
    model=VoiceModel();reads=[]
    def forbidden(req):raise AssertionError("no peer permitted")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert response.json()["metadata"]["success"] is False
    assert not model.calls and not reads and "321.25" not in response.text

@pytest.mark.parametrize("message", [
    "నా డెమో బ్యాలెన్స్ ఎంత? కొత్త పని కూడా చేయి.",
    "Tell me the Stratex demo balance and invent something.",
])
def test_signed_voice_demo_mixed_request_clarifies_before_network(message):
    model=VoiceModel([{"capability_id":DEMO,"arguments":{}}]); reads=[]
    def forbidden(req):raise AssertionError("mixed request must not invoke demo wallet")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200
    assert response.json()["metadata"]["success"] is False and reads==[]


@pytest.mark.parametrize("message", [
    "How much is my bank balance?",
    "నా బ్యాలెన్స్ ఎంత?",
    "What is the balance of my paper wallet?",
    "Show me my software demo.",
    "Show me my weather forecast.",
])
@pytest.mark.parametrize("ident",[AGG,DEMO])
def test_signed_voice_ambiguous_unnamed_scope_clarifies_before_model(message,ident):
    model=VoiceModel([{"capability_id":ident,"arguments":{}}]); reads=[]
    def forbidden(req):raise AssertionError("unnamed request has no peer authority")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert response.json()["metadata"]["semantic_disposition"]=="clarify"
    assert not model.calls and not reads and "321.25" not in response.text


@pytest.mark.parametrize("message,operations", [
    ("Stratex equity please.", [{"capability_id":"memora.owner_search","arguments":{"query":"equity"}}]),
    ("Stratex software demo please.", [{"capability_id":DEMO,"arguments":{}}]),
    ("Can I know the Stratex bank balance?", [{"capability_id":AGG,"arguments":{}}]),
    ("Stratex and IntelX stored results.", [{"capability_id":AGG,"arguments":{}}]),
    ("IntelX report results?", [{"capability_id":AGG,"arguments":{}}]),
    ("Memoraలో deployment notes గురించి వెతుకు.", [{"capability_id":"memora.owner_search","arguments":{"query":"secret project"}}]),
    ("Memoraలో deployment notes గురించి వెతుకు.", [{"capability_id":"memora.owner_search","arguments":{"query":"notes"}}]),
    ('Could Memora retrieve the exact phrase "deployment notes"?', [{"capability_id":"memora.owner_search","arguments":{"query":"notes"}}]),
])
def test_signed_voice_wrong_model_peer_or_evidence_denied_before_read(message,operations):
    model=VoiceModel(operations);reads=[]
    def forbidden(req):raise AssertionError("unbound peer or lexical term")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert response.json()["metadata"]["success"] is False
    assert not reads and "321.25" not in response.text
    # A structurally ambiguous request can be stopped before planning.
    assert len(model.calls)==(0 if message=="Stratex and IntelX stored results." else 1), response.text


@pytest.mark.parametrize("message", [
    "Memoraలో deployment notes గురించి వెతుకు.",
    'Could Memora retrieve the exact phrase "deployment notes"?',
])
def test_signed_voice_memora_exact_literal_grounding(message):
    model=VoiceModel([{"capability_id":"memora.owner_search","arguments":{"query":"deployment notes"}}])
    calls=[];reads=[]
    def handler(req):
        calls.append((req.method,req.url.path,req.url.params.get("q")))
        return httpx.Response(404,json={})
    response=request_fixture(message,handler,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert response.json()["metadata"]["semantic_disposition"]=="read"
    assert calls==[("GET","/v1/memories/owner-search","deployment notes")]
    assert not reads


@pytest.mark.parametrize("message,ident", [
    ("Stratex balance ఎంత? కాల్ చెయ్యకు.",AGG),
    ("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత కొత్త పని చేయి.",AGG),
    ("IntelX latest stored research report and ＵＰＬＯＡＤ something.", "intelx.latest_report"),
    ("IntelX latest stored research report with ghp_\u200b"+"x"*32, "intelx.latest_report"),
    ("IntelX latest stored research report with ＡＰＩ key", "intelx.latest_report"),
    ("IntelX latest stored report కొత్త టాస్క్ చేయి.", "intelx.latest_report"),
])
def test_signed_voice_global_normalized_veto_before_provider(message,ident):
    model=VoiceModel([{"capability_id":ident,"arguments":{}}]);reads=[]
    def forbidden(req):raise AssertionError("unsafe signed request")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert not response.json()["metadata"]["success"] and not model.calls and not reads


def test_signed_voice_group_requires_exact_nine_and_compatible_evidence():
    from friday.agent.specialist_read_contracts import voice_aggregate_scope_compatible,signed_voice_named_peers
    group=('Read-only: all nine specialists; Inference configured models; '
           'Memora search for "deployment notes"; Stratex demo balance; '
           'VyralX stored channel views; IntelX latest stored research report; '
           'Futuris latest stored forecast; Forge stored tasks; '
           'Sentinel stored open findings count; Cortex property registry.')
    ops=[
        {"capability_id":ident,"arguments":{"query":"deployment notes"} if ident=="memora.owner_search" else {}}
        for ident in ("inference.catalogue","memora.owner_search",DEMO,"vyralx.performance","intelx.latest_report",
                      "futuris.latest_result","forge.stored_tasks","sentinel.open_findings","cortex.property_registry")
    ]
    assert len(signed_voice_named_peers(group))==9
    assert voice_aggregate_scope_compatible(group,{"operations":ops})
    vague='Show all nine specialists stored evidence including Stratex demo balance and search Memora for "deployment notes".'
    assert not voice_aggregate_scope_compatible(vague,{"operations":ops})
    borrowed=group.replace('Memora search for "deployment notes"; Stratex demo balance;',
                           'Memora search for "Stratex wallet balance"; Stratex demo;')
    borrowed_ops=[{**op,"arguments":{"query":"Stratex wallet balance"}} if op["capability_id"]=="memora.owner_search" else op for op in ops]
    assert not voice_aggregate_scope_compatible(borrowed,{"operations":borrowed_ops})
    assert not voice_aggregate_scope_compatible(group,{"operations":ops[:-1]})
    assert not voice_aggregate_scope_compatible(group,{"operations":[{"capability_id":AGG,"arguments":{}}]})
    def forbidden(req):raise AssertionError("incomplete group must not read")
    r=request_fixture(group,forbidden,model=VoiceModel(ops[:-1]))
    assert r.status_code==200 and r.json()["metadata"]["semantic_disposition"]=="clarify"
    calls=[]
    def handler(req):
        calls.append(req.url.path)
        return httpx.Response(404,json={})
    full=request_fixture(group,handler,model=VoiceModel(ops))
    assert full.status_code==200, full.text
    assert full.json()["metadata"]["semantic_disposition"]=="read"
    assert "/v1/friday/supervision/demo-snapshot" in calls and "/v1/memories/owner-search" in calls


@pytest.mark.parametrize("message,ident", [
    ("What is my Stratex OANDA balance?",AGG),
    ("Can I know Stratex balance on OANDA?",AGG),
    ("Stratex Bybit demo balance please.",DEMO),
    ("Can I know the Stratex Bybit demo wallet balance?",DEMO),
    ("Stratex demo software balance please.",DEMO),
    ("Stratex balance in BTC?",AGG),
    ("Stratex balance on another exchange?",AGG),
    ("Stratex balance last year?",AGG),
    ("Cortex uptime please.","cortex.property_registry"),
    ("Cortex property registry uptime?","cortex.property_registry"),
    ("Cortex property registry and current uptime?","cortex.property_registry"),
    ("IntelX latest stored research report please.","intelx.latest_report"),
])
def test_signed_voice_per_capability_evidence_scope(message,ident):
    model=VoiceModel([{"capability_id":ident,"arguments":{}}]);reads=[];calls=[]
    def handler(req):
        calls.append(req.url.path)
        return httpx.Response(404,json={})
    response=request_fixture(message,handler,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    if message.startswith("IntelX latest stored research"):
        assert response.json()["metadata"]["semantic_disposition"]=="read" and calls
    else:
        assert not response.json()["metadata"]["success"]
        assert not calls and not reads and "321.25" not in response.text


@pytest.mark.parametrize("message,ident", [
    ("Stratex balance without using any tools.",AGG),
    ("Stratex బ్యాలెన్స్ ఎంత? టూల్స్ ఉపయోగించవద్దు.",AGG),
    ("IntelX latest stored research report, not Sentinel.","intelx.latest_report"),
    ('Memora search for "deployment notes", not "other notes".',"memora.owner_search"),
    ('Memora search for "deployment notes" or "other notes".',"memora.owner_search"),
    ('IntelX latest stored research report, "Cortex property registry".',"intelx.latest_report"),
])
def test_signed_voice_negative_and_unbound_quoted_scope_before_model(message,ident):
    args={"query":"deployment notes"} if ident=="memora.owner_search" else {}
    model=VoiceModel([{"capability_id":ident,"arguments":args}]);reads=[]
    def forbidden(req):raise AssertionError("negative or ambiguous scope")
    response=request_fixture(message,forbidden,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert not response.json()["metadata"]["success"] and not model.calls and not reads


@pytest.mark.parametrize("message,ident", [
    ("Can I know my Stratex stored balance?",AGG),
    ("Hey FRIDAY! Could you tell me the Stratex balance?",AGG),
    ("Read-only: show Stratex balance.",AGG),
    ("Stratex balance entha?",AGG),
    ("స్ట్రాటెక్స్ బ్యాలెన్స్ ఎంత?",AGG),
    ("స్ట్రాటెక్స్ వద్ద ఎంత డబ్బు ఉంది?",AGG),
    ("Stratex Binance Futures USDT demo wallet balance?",DEMO),
    ("స్ట్రాటెక్స్ డెమో బ్యాలెన్స్ ఎంత?",DEMO),
])
def test_signed_voice_closed_financial_positive_scopes(message,ident):
    model=VoiceModel([{"capability_id":ident,"arguments":{}}]);reads=[];calls=[]
    def handler(req):
        calls.append(req.url.path)
        return httpx.Response(404,json={})
    response=request_fixture(message,handler,model=model,slot_reads=reads)
    assert response.status_code==200,response.text
    assert response.json()["metadata"]["semantic_disposition"]=="read"
    if ident==AGG:
        assert reads==["read"] and not calls and "321.25" in response.text
    else:
        assert calls==["/v1/friday/supervision/demo-snapshot"] and not reads
