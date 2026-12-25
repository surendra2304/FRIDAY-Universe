"""Unmounted opt-in voice action adapter; separate from FRIDAY chat and owner-read.

A trusted voice worker must bind the actual observed owner's spoken input to
one exact typed intent. A model proposal alone cannot create a signed action.
No live worker enrollment or production mount is enabled by this module.
"""
from __future__ import annotations

import json
import hashlib
import re
import threading
import unicodedata
from dataclasses import dataclass
from urllib.parse import urlencode, urlsplit

from fastapi import Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict

from friday.voice.owner_session import (
    VoiceOwnerSessionRegistry, VoiceOwnerDenied, make_voice_bridge_assertion,
    usable_voice_signing_key, verify_owner_session_metadata, _sign, _verify, _unique,
)
from .device_pairing import DevicePairingDenied, _public_browser_url
from .scoped_device_transport import build_scoped_router

_SECRET = re.compile(r"(?i)(?:password|passphrase|api[-_ ]?key|authorization|credential|access[-_ ]?token|secret|bearer|sk-[a-z0-9_-]{12,})")
_APP = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")
_ACTIONS = frozenset({"open_app", "open_url", "search_web"})

def _typed_intent(intent):
    if not isinstance(intent, dict) or set(intent) != {"action","arguments"}:
        raise DevicePairingDenied("invalid typed voice intent")
    action,args = intent["action"],intent["arguments"]
    if not isinstance(action,str) or action not in _ACTIONS or not isinstance(args,dict):
        raise DevicePairingDenied("unsupported voice action")
    if action=="open_app" and set(args)=={"app_id"} and isinstance(args["app_id"],str) and _APP.fullmatch(args["app_id"]):
        return "open_app",{"app_id":args["app_id"]}
    if action=="open_url" and set(args)=={"url"}:
        url=_public_browser_url(args["url"])
        parsed=urlsplit(url)
        # Do not send signed/private URLs, credential-bearing query parameters,
        # fragments or local destinations; safe search has its own typed input.
        if parsed.scheme!="https" or parsed.query or parsed.fragment or _SECRET.search(parsed.path):
            raise DevicePairingDenied("private or parameterized navigation denied")
        return "open_url",{"url":url}
    if action=="search_web" and set(args)=={"query"}:
        query=args["query"]
        if (not isinstance(query,str) or query!=query.strip() or not 1<=len(query)<=160
                or any(not (ch.isalnum() or ch in " .,-'?" or unicodedata.category(ch).startswith("M")) for ch in query)
                or not any(ch.isalnum() for ch in query) or _SECRET.search(query)):
            raise DevicePairingDenied("invalid or sensitive search input")
        return "open_url",{"url":"https://www.google.com/search?"+urlencode({"q":query})}
    raise DevicePairingDenied("invalid typed voice arguments")


# This is an authorization check, not a general conversational planner.
# Accept only one explicitly spoken literal operation. No model-inferred aliases,
# pronouns, remembered URLs, extra tool steps or quoted / negated commands.
_APP_UTTERANCE = re.compile(r"(?i)^(?:please +)?(?:open|launch) +(?:the +)?(?:app +)?([a-z][a-z0-9_-]{0,31})(?: +please)?[.!]?$", re.ASCII)
_URL_UTTERANCE = re.compile(r"(?i)^(?:please +)?(?:open|visit|navigate to) +(?:the website +)?(https://[^\s]+)(?: +please)?$", re.ASCII)
_SEARCH_UTTERANCE = re.compile(r"(?i)^(?:please +)?search(?: +the web)? +for +(.+)$")
_COMPOSITE = re.compile(r"(?i)\b(?:and|then|also|after|before) +(?:please +)?(?:open|launch|visit|navigate|search|run|execute|read|write|send|click|type|download|delete)\b")
_NEGATED = re.compile(r"(?i)\b(?:don['’]t|do not|never|not|instead of) +(?:open|launch|visit|navigate|search)\b")


def verify_literal_spoken_action(transcript: str, intent: dict) -> None:
    """Fail closed if the exact proposed target is not the sole spoken action.

    Only the trusted worker's finalized observed participant transcript may
    reach this gate. It also runs on the server to defend against an erroneous
    signer. Unsupported natural-language phrasing remains ordinary chat;
    absence of authorization must never fall back to broad desktop control.
    """
    _typed_intent(intent)
    text = unicodedata.normalize("NFC", transcript).strip()
    if _COMPOSITE.search(text) or _NEGATED.search(text):
        raise DevicePairingDenied("multiple or negated voice actions denied")
    action, args = intent["action"], intent["arguments"]
    if action == "open_app":
        match = _APP_UTTERANCE.fullmatch(text)
        if match and match.group(1).lower() == args["app_id"]:
            return
    elif action == "open_url":
        match = _URL_UTTERANCE.fullmatch(text)
        # Do not rewrite, strip suffix punctuation, or case-fold a URL.
        if match and match.group(1) == args["url"]:
            return
    elif action == "search_web":
        match = _SEARCH_UTTERANCE.fullmatch(text)
        # NFC and case-fold are allowed for linguistic matching only; no
        # inferred terms or substring match. The literal query stays intact.
        if match and match.group(1).casefold() == unicodedata.normalize("NFC", args["query"]).casefold():
            return
    raise DevicePairingDenied("typed action does not match an explicit spoken target")


def exact_voice_action_message(transcript, device_id, intent):
    """Worker/server canonical request; no model-generated authority bit."""
    if (not isinstance(transcript,str) or not 1<=len(transcript)<=1000
            or any(ord(ch)<32 or ord(ch)==127 for ch in transcript)
            or _SECRET.search(transcript) or not isinstance(device_id,str)
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}",device_id)):
        raise DevicePairingDenied("invalid or sensitive owner utterance")
    verify_literal_spoken_action(transcript, intent)
    return json.dumps({"transcript":transcript,"device_id":device_id,"intent":intent},
                      sort_keys=True,separators=(",",":"),ensure_ascii=False)


def make_worker_action_assertion(key, metadata, *, room, identity, participant_sid,
                                 transcript, device_id, intent, explicit_spoken_action_verified=False):
    """Trusted worker only, after actual participant and explicit intent gate.

    Keep this function outside any model-facing tool registry. The worker may
    select a typed proposal only under its verified spoken-intent policy; room
    metadata and a model's proposal alone are not a signature.
    """
    if explicit_spoken_action_verified is not True:
        raise DevicePairingDenied("worker has not verified explicit spoken action")
    message=exact_voice_action_message(transcript,device_id,intent)
    return make_voice_bridge_assertion(key,metadata,room=room,identity=identity,
        participant_sid=participant_sid,message=message,operation="device_action")


 
def _scoped_worker_metadata(key, enrollment, device_id, capabilities, app_ids, expires_at):
    """Attach a dedicated signed action scope for authenticated RTC admission.

    Legacy owner-room metadata is retained for existing explicit signer tests;
    only this envelope can bind a device action worker. Admission remains an
    owner-authenticated API responsibility; a client cannot mint this token.
    """
    owner_metadata = enrollment["metadata"]
    owner_token = verify_owner_session_metadata(
        key, owner_metadata, room=enrollment["room"], identity=enrollment["identity"])
    claim = {
        "owner_token_sha256": hashlib.sha256(owner_token.encode()).hexdigest(),
        "room": enrollment["room"], "identity": enrollment["identity"],
        "device_id": device_id, "capabilities": sorted(capabilities),
        "app_ids": sorted(app_ids), "expires_at": expires_at,
    }
    return json.dumps({
        "friday_owner_session": owner_token,
        "friday_device_scope": _sign(key, "friday-device-room-v1", claim),
    }, sort_keys=True, separators=(",", ":"))


def verify_worker_device_metadata(key, metadata, *, room, identity, now=None):
    """Return exact trusted device scope and legacy owner metadata or deny."""
    import hashlib
    import time
    if not isinstance(metadata, str) or len(metadata) > 8192:
        raise DevicePairingDenied("missing signed device enrollment")
    try:
        obj = json.loads(metadata, object_pairs_hook=_unique)
        if not isinstance(obj, dict) or set(obj) != {"friday_owner_session", "friday_device_scope"}:
            raise DevicePairingDenied("missing signed device enrollment")
        original = json.dumps({"friday_owner_session": obj["friday_owner_session"]})
        token = verify_owner_session_metadata(key, original, room=room, identity=identity, now=now)
        claim = _verify(key, "friday-device-room-v1", obj["friday_device_scope"])
        current = int(time.time()) if now is None else now
        if (set(claim) != {"owner_token_sha256", "room", "identity", "device_id", "capabilities",
                          "app_ids", "expires_at"}
                or claim["owner_token_sha256"] != hashlib.sha256(token.encode()).hexdigest()
                or claim["room"] != room or claim["identity"] != identity
                or type(claim["expires_at"]) is not int or claim["expires_at"] <= current
                or not isinstance(claim["device_id"], str)
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}", claim["device_id"])
                or not isinstance(claim["capabilities"], list)
                or not claim["capabilities"] or not all(isinstance(v, str) and v in {"open_app", "open_url"}
                    for v in claim["capabilities"])
                or not isinstance(claim["app_ids"], list) or not all(isinstance(v, str) and _APP.fullmatch(v)
                    for v in claim["app_ids"])):
            raise DevicePairingDenied("invalid signed device scope")
        return original, claim
    except (ValueError, TypeError, KeyError, VoiceOwnerDenied):
        raise DevicePairingDenied("invalid signed device enrollment") from None


@dataclass(frozen=True)
class _Enrollment:
    binding: object
    expires: int


@dataclass(frozen=True)
class _DispatchProof:
    voice_binding: object
    device_binding: object
    command: str
    args_json: str
    nonce: object


class VoiceDeviceActions:
    def __init__(self, authority, key, *, enabled=False):
        self.authority=authority
        self.key=key
        self.enabled=enabled is True and usable_voice_signing_key(key)
        self.registry=VoiceOwnerSessionRegistry(device_action_only=True)
        self._enrolled={}
        self._dispatches={}
        self._lock=threading.Lock()

    def enroll(self, device_id, *, explicit_owner_verified):
        if not self.enabled or explicit_owner_verified is not True:
            raise DevicePairingDenied("voice device actions disabled or owner not authorized")
        binding=self.authority.active_binding(device_id)
        if not ({"open_app","open_url"} & binding.capabilities):
            raise DevicePairingDenied("paired device has no voice action scope")
        import time
        current=int(time.time())
        with self._lock:
            for sid,e in list(self._enrolled.items()):
                if e.expires<=current:
                    self._enrolled.pop(sid,None)
            result=self.registry.issue(self.key,owner_key_verified=True)
            self._enrolled[result["session_id"]]=_Enrollment(binding,min(result["expires_at"],binding.expires_at))
        capabilities = binding.capabilities & {"open_app", "open_url"}
        return {**result,"device_id":device_id,"capabilities":sorted(capabilities),
                "app_ids":sorted(binding.app_ids),"scope":"voice_device_action_only",
                "worker_metadata": _scoped_worker_metadata(
                    self.key, result, device_id, capabilities, binding.app_ids,
                    min(result["expires_at"], binding.expires_at))}

    def revoke(self, session_id, *, explicit_owner_verified):
        if explicit_owner_verified is not True:
            raise DevicePairingDenied("owner authorization required")
        with self._lock:
            self._enrolled.pop(session_id,None)
            return self.registry.revoke(session_id)

    async def authorize(self, proof, device_id, command, args):
        if not self.enabled or not isinstance(proof,_DispatchProof):
            return False
        import time
        with self._lock:
            stored=self._dispatches.pop(proof.nonce,None)
            enrollment=self._enrolled.get(proof.voice_binding.session_id)
            if (stored is not proof or enrollment is None or enrollment.expires<=int(time.time())
                    or enrollment.binding is not proof.device_binding):
                return False
        try:
            return (self.authority.active_binding(device_id) is proof.device_binding
                    and proof.command==command and proof.args_json==json.dumps(args,sort_keys=True,separators=(",",":")))
        except DevicePairingDenied:
            return False

    async def recheck(self, proof, device_id, command, args):
        if not self.enabled or not isinstance(proof,_DispatchProof):
            return False
        import time
        with self._lock:
            enrollment=self._enrolled.get(proof.voice_binding.session_id)
            if enrollment is None or enrollment.expires<=int(time.time()) or enrollment.binding is not proof.device_binding:
                return False
        try:
            return (self.authority.active_binding(device_id) is proof.device_binding
                    and proof.command==command and proof.args_json==json.dumps(args,sort_keys=True,separators=(",",":")))
        except DevicePairingDenied:
            return False

    async def dispatch(self, transport, assertion, transcript, device_id, intent):
        if not self.enabled:
            raise DevicePairingDenied("voice device actions disabled")
        message=exact_voice_action_message(transcript,device_id,intent)
        voice=self.registry.consume(self.key,assertion,message=message,operation="device_action")
        device=self.authority.active_binding(device_id)
        command,args=_typed_intent(intent)
        import time
        with self._lock:
            enrollment=self._enrolled.get(voice.session_id)
            if (enrollment is None or enrollment.expires<=int(time.time()) or enrollment.binding is not device):
                raise DevicePairingDenied("voice enrollment does not bind this active device")
            # Pairing authority validates the exact app or public destination
            # again, including separate bounded DNS checks before send.
            proof=_DispatchProof(voice,device,command,json.dumps(args,sort_keys=True,separators=(",",":")),object())
            self._dispatches[proof.nonce]=proof
        try:
            receipt=await transport.dispatch(proof,device_id,command,args)
            if (not isinstance(receipt,dict) or receipt.get("device_id")!=device_id
                    or receipt.get("command")!=command or receipt.get("evidence_class")!="laptop_client_ack"
                    or receipt.get("acknowledged") is not True or receipt.get("effect_verified") is not False
                    or type(receipt.get("client_reported_ok")) is not bool):
                raise DevicePairingDenied("device receipt unverified")
            # Never send arbitrary client output to the model or imply effect.
            return {"device_id":device_id,"command":command,"request_id":receipt["request_id"],
                    "acknowledged":True,"client_reported_ok":receipt["client_reported_ok"],
                    "effect_verified":False,"automatic_retry":False}
        finally:
            with self._lock:
                self._dispatches.pop(proof.nonce,None)


class EnrollRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    device_id: str


class ActionRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    device_id: str
    transcript: str
    intent: dict


def build_voice_device_candidate(authority, owner_dependency, worker_dependency, key, *, enabled=False, rtc_token_issuer=None):
    actions=VoiceDeviceActions(authority,key,enabled=enabled)
    router,transport=build_scoped_router(authority,owner_dependency,actions.authorize,actions.recheck)
    headers={"Cache-Control":"no-store","Pragma":"no-cache"}
    @router.post("/voice/enroll")
    async def enroll(req:EnrollRequest,_:None=Depends(owner_dependency)):
        try:
            return JSONResponse(actions.enroll(req.device_id,explicit_owner_verified=True),headers=headers)
        except (DevicePairingDenied,VoiceOwnerDenied):
            raise HTTPException(403,"Voice device enrollment unavailable",headers=headers) from None
    # Separate explicit action admission; absent issuer means no RTC route.
    if rtc_token_issuer is not None:
        @router.post("/voice/token")
        async def action_room_token(req: EnrollRequest, _: None = Depends(owner_dependency)):
            enrollment = None
            try:
                enrollment = actions.enroll(req.device_id, explicit_owner_verified=True)
                token = rtc_token_issuer(enrollment)
                return JSONResponse(token, headers=headers)
            except Exception:
                if enrollment is not None:
                    actions.revoke(enrollment["session_id"], explicit_owner_verified=True)
                raise HTTPException(403, "Scoped action room unavailable", headers=headers) from None
    @router.delete("/voice/enroll/{session_id}")
    async def revoke(session_id:str,_:None=Depends(owner_dependency)):
        return JSONResponse({"revoked":actions.revoke(session_id,explicit_owner_verified=True)},headers=headers)
    @router.post("/voice/action")
    async def action(req:ActionRequest,request:Request,_:None=Depends(worker_dependency)):
        proofs=request.headers.getlist("x-friday-device-voice-proof")
        if (len(proofs)!=1 or request.url.query or any(h in request.headers for h in (
            "authorization","x-friday-api-key","x-friday-control-token","x-friday-owner-read-token","x-friday-voice-proof"))):
            raise HTTPException(403,"Dedicated voice action proof required",headers=headers)
        try:
            receipt=await actions.dispatch(transport,proofs[0],req.transcript,req.device_id,req.intent)
            return JSONResponse(receipt,headers=headers)
        except (DevicePairingDenied,VoiceOwnerDenied):
            raise HTTPException(403,"Voice device action unavailable or denied; effect not verified; do not retry automatically",headers=headers) from None
        except TimeoutError:
            return JSONResponse({"acknowledged":False,"effect_verified":False,"outcome_unknown":True,
                                 "automatic_retry":False},status_code=504,headers=headers)
    return router,transport,actions
