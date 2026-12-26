"""Review-only dedicated model privacy receipt contract; no real issuance.

Use a separate key held by the admission service, never existing owner/device
keys. The issuer receives *verified* consent and free-entitlement callbacks,
not caller-supplied booleans. No existing account access or activation here.
"""
from dataclasses import asdict,dataclass
import base64,hashlib,hmac,json
from typing import Callable

MODEL="gemini-transcribe-live-1"
PURPOSE="dedicated_speech_recognition"
MAX_TTL=300

@dataclass(frozen=True)
class PrivacyAdmission:
    version:int
    room:str
    participant_sid:str
    track_sid:str
    room_generation:int
    model:str
    purpose:str
    consent_evidence_id:str
    free_entitlement_evidence_id:str
    nonce:str
    issued_at:int
    expires_at:int

def _valid(a,now):
    strings=(a.room,a.participant_sid,a.track_sid,a.consent_evidence_id,
             a.free_entitlement_evidence_id,a.nonce)
    return (type(a.version) is int and a.version==1
            and type(a.room_generation) is int and a.room_generation>0
            and all(isinstance(x,str) and 0<len(x)<=256 for x in strings)
            and a.model==MODEL and a.purpose==PURPOSE
            and type(a.issued_at) is int and type(a.expires_at) is int
            and a.issued_at<=now<a.expires_at
            and 0<a.expires_at-a.issued_at<=MAX_TTL)

def _canonical(a):
    return json.dumps(asdict(a),sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()

def _key_ok(key):
    return isinstance(key,bytes) and len(key)>=32

def _pack(data):return base64.urlsafe_b64encode(data).decode().rstrip("=")
def _unpack(data):return base64.b64decode(data+"="*((-len(data))%4),altchars=b"-_",validate=True)

def issue_review_receipt(a,*,separate_key:bytes,now:int,verified_consent:Callable,
                         verified_free_entitlement:Callable):
    """Only an issuer with independent evidence checks may sign."""
    if not _key_ok(separate_key) or not _valid(a,now):
        raise ValueError("dedicated privacy admission denied")
    if verified_consent(a) is not True or verified_free_entitlement(a) is not True:
        raise ValueError("dedicated privacy admission denied")
    data=_canonical(a)
    return _pack(data)+"."+_pack(hmac.digest(separate_key,data,"sha256"))

class Verifier:
    def __init__(self,*,separate_key:bytes,expected_room_generation:int,
                 now:Callable,claim_nonce:Callable,is_revoked:Callable):
        self.key=separate_key
        self.generation=expected_room_generation
        self.now=now
        self.claim=claim_nonce
        self.is_revoked=is_revoked
        self.claimed=None

    def verify(self,token,*,room,participant_sid,track_sid,model):
        try:
            if not _key_ok(self.key) or not isinstance(token,str) or len(token)>8192:
                return False
            payload,signature=token.split(".")
            data=_unpack(payload)
            if not hmac.compare_digest(hmac.digest(self.key,data,"sha256"),_unpack(signature)):
                return False
            a=PrivacyAdmission(**json.loads(data))
            if _canonical(a)!=data or not _valid(a,self.now()):
                return False
            if (a.room,a.participant_sid,a.track_sid,a.room_generation,a.model)!=(
                room,participant_sid,track_sid,self.generation,model):
                return False
            # Revocation check is required and must be explicitly negative.
            if self.is_revoked(a) is not False:
                return False
            fingerprint=hashlib.sha256(data).digest()
            if self.claimed is None:
                # production must claim atomically across all workers/rooms;
                # this injected callback is not a process-local replay cache.
                if self.claim(a) is not True:return False
                self.claimed=fingerprint
            return hmac.compare_digest(self.claimed,fingerprint)
        except Exception:
            return False
