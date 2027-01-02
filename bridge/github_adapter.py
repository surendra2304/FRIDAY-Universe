"""Native Bridge GitHub adapter: one trusted credential-scope V6 fence.

Explicit operator-provisioned pinned journal, stable HMAC intent key and TLS
transport. No implicit bootstrap or publicly exposed recovery. This review
candidate is not a deployment or authorization policy for arbitrary shell.
"""
from __future__ import annotations

from dataclasses import dataclass
import base64
import hashlib
import hmac
import json
import os
import re
import sqlite3
import time
from urllib.parse import urlsplit, unquote, quote, parse_qsl, urlencode
import uuid
import httpx

from persistent_gate import PersistentGate, JournalIdentity, Operation, Outcome, canonical_digest, gated_put

_API="https://api.github.com"
_METHODS={"GET","HEAD","POST","PUT","PATCH","DELETE"}
_SHA=re.compile(r"[0-9a-f]{40}\Z")
_REPO=re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
_CTL=re.compile(r"[\x00-\x20\x7f\\]")
_BODY_LIMIT=2*1024*1024
_RESPONSE_LIMIT=4*1024*1024
_LOG_LIMIT=8*1024*1024

class PolicyError(ValueError):
    pass

def _json_bytes(value):
    try:
        raw=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    except (ValueError,TypeError,OverflowError):
        raise PolicyError("invalid_json_payload") from None
    if len(raw)>_BODY_LIMIT:raise PolicyError("request_body_too_large")
    return raw

def _sha(value):
    return isinstance(value,str) and _SHA.fullmatch(value) is not None

def _id(value):
    return type(value) is int and value>0

def _git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def _blob_bytes(body):
    try:
        content=body["content"];encoding=body.get("encoding","utf-8")
        if not isinstance(content,str):raise ValueError()
        if encoding=="base64":return base64.b64decode(content,validate=True)
        if encoding=="utf-8":return content.encode()
        raise ValueError()
    except (KeyError,TypeError,ValueError):
        raise PolicyError("invalid_git_blob_content") from None

def _canon_path(path):
    if not isinstance(path,str) or len(path)>4096 or not path.startswith("/") or path.startswith("//") or _CTL.search(path):
        raise PolicyError("invalid_github_api_path")
    u=urlsplit(path)
    if u.scheme or u.netloc or u.fragment:raise PolicyError("invalid_github_api_path")
    try:decoded=unquote(u.path,errors="strict")
    except (UnicodeError,ValueError):raise PolicyError("invalid_github_api_path") from None
    if _CTL.search(decoded) or "%" in decoded or any(x in {"",".",".."} for x in decoded[1:].split("/")):
        raise PolicyError("ambiguous_github_api_path")
    # Canonical paths remain only on the fixed API origin. Controlled query
    # pairs are reconstructed, never interpreted as URLs.
    try:q=parse_qsl(u.query,keep_blank_values=True,max_num_fields=40,errors="strict")
    except (UnicodeError,ValueError):raise PolicyError("invalid_github_query") from None
    if any(_CTL.search(k) or "\x00" in v or "\r" in v or "\n" in v for k,v in q):
        raise PolicyError("invalid_github_query")
    return quote(decoded,safe="/-._~"),q

def _repo_parts(path):
    m=re.match(r"^/repos/([^/]+/[^/]+)/(.+)$",unquote(path))
    if not m or not _REPO.fullmatch(m.group(1)):return None,None
    return m.group(1),m.group(2)

def _valid_branch(branch):
    return (isinstance(branch,str) and 1<=len(branch)<=200 and
            re.fullmatch(r"[A-Za-z0-9._/-]+",branch) is not None and
            not branch.startswith(("-","/")) and not ".." in branch and
            all(x not in {"",".",".."} for x in branch.split("/")))

@dataclass(frozen=True)
class MutationBoundary:
    repo:str
    default_branch:str
    review_prefix:str
    base_commit_sha:str
    base_tree_sha:str
    def valid(self):
        return (isinstance(self.repo,str) and _REPO.fullmatch(self.repo) is not None
            and _valid_branch(self.default_branch)
            and isinstance(self.review_prefix,str) and self.review_prefix.endswith("/")
            and _valid_branch(self.review_prefix[:-1]) and _sha(self.base_commit_sha) and _sha(self.base_tree_sha))
    def isolated(self,branch):
        return (_valid_branch(branch) and branch.startswith(self.review_prefix)
            and len(branch)>len(self.review_prefix) and branch not in {self.default_branch,"main","master"})

def _policy(method,path,body,*,boundary=None,contents_preflight=False):
    if method in {"GET","HEAD"}:
        if body is not None:raise PolicyError("read_body_not_allowed")
        return "read"
    if not isinstance(body,dict):raise PolicyError("mutation_body_required")
    repo,tail=_repo_parts(path)
    if not repo:raise PolicyError("unsupported_mutation_route")
    if not isinstance(boundary,MutationBoundary) or not boundary.valid():raise PolicyError("mutation_policy_not_configured")
    if repo!=boundary.repo:raise PolicyError("mutation_repo_not_allowlisted")
    if method=="POST" and tail=="git/blobs":
        if not set(body)<={"content","encoding"}:raise PolicyError("unsupported_mutation_fields")
        _blob_bytes(body);return "blob"
    if method=="POST" and tail=="git/trees":
        if not set(body)<={"base_tree","tree"} or ("base_tree" in body and not _sha(body["base_tree"])):
            raise PolicyError("invalid_git_tree_base")
        items=body.get("tree")
        if not isinstance(items,list) or not items or len(items)>500 or any(not isinstance(x,dict) or not isinstance(x.get("path"),str) or not x["path"] for x in items):
            raise PolicyError("invalid_git_tree_intent")
        # GitHub root-level tree response cannot establish arbitrary nested
        # leaf edits. Compose only single-level entries and previously verified
        # child-tree objects; nested path requests are denied before transport.
        if len({item["path"] for item in items})!=len(items):raise PolicyError("duplicate_tree_entry")
        for item in items:
            if not set(item)<={"path","mode","type","sha","content"}:raise PolicyError("unsupported_mutation_fields")
            name=item["path"]
            if "/" in name or name in {".",".."} or _CTL.search(name):
                raise PolicyError("unverified_nested_tree_path_refused")
            if item.get("type")=="tree" and item.get("sha") is not None and not _sha(item.get("sha")):
                raise PolicyError("invalid_child_tree_identity")
        return "tree"
    if method=="POST" and tail=="git/commits":
        if not set(body)<={"message","tree","parents"} or not isinstance(body.get("message"),str) or not _sha(body.get("tree")) or not isinstance(body.get("parents"),list) or not all(_sha(x) for x in body["parents"]):
            raise PolicyError("invalid_git_commit_intent")
        return "commit"
    if method=="POST" and tail=="git/refs":
        if set(body)!={"ref","sha"}:raise PolicyError("unsupported_mutation_fields")
        r=body.get("ref")
        if not isinstance(r,str) or not r.startswith("refs/heads/") or not boundary.isolated(r[11:]) or not _sha(body.get("sha")):
            raise PolicyError("invalid_git_ref_intent")
        return "ref_create"
    if method=="PATCH" and tail.startswith("git/refs/heads/"):
        if not set(body)<={"sha","force"}:raise PolicyError("unsupported_mutation_fields")
        if body.get("force",False) is not False or not _sha(body.get("sha")) or not boundary.isolated(tail[len("git/refs/heads/"):]):
            raise PolicyError("force_or_invalid_ref_update_refused")
        return "ref_update"
    if method=="POST" and tail=="pulls":
        if not set(body)<={"title","body","head","base","draft","maintainer_can_modify"} or not all(isinstance(body.get(k),str) and body[k] for k in ("title","head","base")):
            raise PolicyError("invalid_pull_request_intent")
        if not boundary.isolated(body["head"]) or body["base"]!=boundary.default_branch:raise PolicyError("review_pr_ref_policy_refused")
        return "pull_create"
    if method=="PATCH" and re.fullmatch(r"pulls/[1-9][0-9]*",tail):
        if not body or not set(body)<={"title","body","state","base","maintainer_can_modify"}:
            raise PolicyError("unsupported_pull_update_fields")
        if "base" in body and body["base"]!=boundary.default_branch:raise PolicyError("unapproved_pull_base")
        return "pull_update"
    if method=="POST" and re.fullmatch(r"issues/[1-9][0-9]*/comments",tail):
        if set(body)!={"body"}:raise PolicyError("unsupported_mutation_fields")
        if not isinstance(body.get("body"),str):raise PolicyError("invalid_issue_comment_intent")
        return "issue_comment"
    if method=="POST" and tail=="issues":
        if not set(body)<={"title","body"} or not isinstance(body.get("title"),str):raise PolicyError("invalid_issue_intent")
        return "issue_create"
    if method=="PATCH" and re.fullmatch(r"issues/[1-9][0-9]*",tail):
        if not body or not set(body)<= {"title","body","state"}:raise PolicyError("unsupported_issue_update_fields")
        return "issue_update"
    if method=="POST" and re.fullmatch(r"pulls/[1-9][0-9]*/reviews",tail):
        if body.get("event") not in {"APPROVE","REQUEST_CHANGES","COMMENT"} or not set(body)<={"event","body","commit_id"}:
            raise PolicyError("unsupported_review_intent")
        return "review"
    if method=="PUT" and tail.startswith("contents/"):
        if not contents_preflight:raise PolicyError("use_guarded_github_write_file")
        if set(body)!={"message","content","branch","sha"}:raise PolicyError("unsupported_mutation_fields")
        if not boundary.isolated(body.get("branch")):raise PolicyError("isolated_review_branch_required")
        return "contents_update"
    raise PolicyError("unsupported_mutation_receipt_policy")

@dataclass(frozen=True)
class Intent:
    method:str
    path:str
    query:tuple
    body:object
    accept:str
    policy:str
    def descriptor(self):
        return {"method":self.method,"path":self.path,"query":self.query,"body":self.body,"accept":self.accept,"policy":self.policy}

class WireResponse:
    """Bounded in-memory upstream envelope. Normalized receipt identity is
    separate from the original upstream body returned on first observation."""
    def __init__(self,status,headers,body,complete,intent,operation):
        self.status_code=status;self.headers=dict(headers);self._body=bytes(body)
        self.complete=complete;self.intent=intent;self.operation=operation
    @property
    def text(self):
        return self._body.decode("utf-8",errors="replace")
    def raw_json(self):
        if not self.complete:raise ValueError("response_incomplete")
        return json.loads(self._body)
    def json(self):
        raw=self.raw_json()
        # V6 safe-resource extractor expects sha; API refs expose object.sha.
        # This copy is only for the journal receipt; callers see raw_json().
        if self.intent.policy in {"ref_create","ref_update"} and isinstance(raw,dict):
            obj=raw.get("object")
            if isinstance(obj,dict) and _sha(obj.get("sha")):return dict(raw,sha=obj["sha"])
        return raw

def _response_url(raw,repo,suffix):
    url=raw.get("url")
    return isinstance(url,str) and url==_API+"/repos/"+repo+"/"+suffix

def _git_tree_sha(entries):
    ordered=[]
    for item in entries:
        if not isinstance(item,dict):return None
        name=item.get("path");mode=item.get("mode");sha=item.get("sha")
        if (not isinstance(name,str) or not name or "/" in name or "\x00" in name
            or mode not in {"040000","100644","100755","120000","160000"} or not _sha(sha)):
            return None
        raw_name=name.encode("utf-8")
        key=raw_name+(b"/" if mode=="040000" else b"")
        ordered.append((key,(mode.lstrip("0")+" ").encode()+raw_name+b"\0"+bytes.fromhex(sha)))
    if len({k for k,_ in ordered})!=len(ordered):return None
    data=b"".join(v for _,v in sorted(ordered))
    return hashlib.sha1(b"tree "+str(len(data)).encode()+b"\0"+data).hexdigest()

def _receipt_verified(op,status,resource,response):
    """Trusted actual API response semantics tied to the immutable intent.
    This validates an observed GitHub resource receipt, not downstream CI,
    merge, or a separate readback/production verification."""
    if not isinstance(response,WireResponse) or not response.complete or response.operation!=op:
        return False
    try:
        raw=response.raw_json()
        if not isinstance(raw,dict):return False
        p=response.intent.policy;b=response.intent.body
        repo,tail=_repo_parts(response.intent.path)
        if p=="blob":
            expected=_git_blob(_blob_bytes(b))
            return status==201 and raw.get("sha")==expected and _response_url(raw,repo,"git/blobs/"+expected)
        if p=="tree":
            sha=raw.get("sha");entries=raw.get("tree")
            if (status!=201 or not _sha(sha) or not isinstance(entries,list) or raw.get("truncated") is True
                or not _response_url(raw,repo,"git/trees/"+sha) or _git_tree_sha(entries)!=sha):return False
            # GitHub's tree response is root-level. Verify direct edits when
            # represented; nested components have a root tree identity, with
            # independent recursive readback required before relying on contents.
            by_path={x.get("path"):x for x in entries if isinstance(x,dict)}
            for edit in b["tree"]:
                name=edit["path"];head=name.split("/",1)[0]
                got=by_path.get(head)
                if "/" in name:
                    return False
                elif edit.get("sha") is None and "sha" in edit:
                    if got is not None:return False
                else:
                    if not isinstance(got,dict) or got.get("mode")!=edit.get("mode") or got.get("type")!=edit.get("type"):return False
                    expected=edit.get("sha")
                    if expected is None and isinstance(edit.get("content"),str):expected=_git_blob(edit["content"].encode())
                    if not _sha(expected) or got.get("sha")!=expected:return False
            return True
        if p=="commit":
            sha=raw.get("sha");parents=raw.get("parents")
            return (status==201 and _sha(sha) and _response_url(raw,repo,"git/commits/"+sha)
                and raw.get("message")==b["message"] and isinstance(raw.get("tree"),dict)
                and raw["tree"].get("sha")==b["tree"] and isinstance(parents,list)
                and [x.get("sha") for x in parents if isinstance(x,dict)]==b["parents"])
        if p in {"ref_create","ref_update"}:
            ref=b["ref"] if p=="ref_create" else "refs/"+tail[len("git/refs/"):]
            return (status==(201 if p=="ref_create" else 200) and raw.get("ref")==ref
                    and isinstance(raw.get("object"),dict) and raw["object"].get("sha")==b["sha"]
                    and _response_url(raw,repo,"git/"+ref))
        if p=="pull_create":
            num=raw.get("number")
            return (status==201 and _id(num) and _id(raw.get("id")) and _response_url(raw,repo,"pulls/"+str(num))
             and raw.get("title")==b["title"] and (raw.get("body") or "")==(b.get("body") or "")
             and isinstance(raw.get("head"),dict) and raw["head"].get("ref")==b["head"]
             and isinstance(raw.get("base"),dict) and raw["base"].get("ref")==b["base"]
             and all(raw.get(k)==b[k] for k in ("draft","maintainer_can_modify") if k in b))
        if p=="pull_update":
            num=raw.get("number")
            return (status==200 and _id(num) and str(num)==tail.split("/")[1] and _id(raw.get("id"))
                 and _response_url(raw,repo,"pulls/"+str(num))
                 and all(raw.get(k)==v for k,v in b.items() if k!="base")
                 and ("base" not in b or isinstance(raw.get("base"),dict) and raw["base"].get("ref")==b["base"]))
        if p=="issue_comment":
            i=raw.get("id");issue=tail.split("/")[1]
            return status==201 and _id(i) and raw.get("body")==b["body"] and _response_url(raw,repo,"issues/comments/"+str(i)) and raw.get("issue_url")==_API+"/repos/"+repo+"/issues/"+issue
        if p in {"issue_create","issue_update"}:
            n=raw.get("number")
            return (status==(201 if p=="issue_create" else 200) and _id(n) and _id(raw.get("id"))
                    and _response_url(raw,repo,"issues/"+str(n))
                    and (p=="issue_create" or str(n)==tail.split("/")[1])
                    and all(raw.get(k)==v for k,v in b.items() if k in {"title","body","state"}))
        if p=="review":
            n=tail.split("/")[1];i=raw.get("id")
            expected={"APPROVE":"APPROVED","REQUEST_CHANGES":"CHANGES_REQUESTED","COMMENT":"COMMENTED"}[b["event"]]
            return (status==200 and _id(i) and raw.get("pull_request_url")==_API+"/repos/"+repo+"/pulls/"+n
                    and raw.get("state")==expected and (raw.get("body") or "")==(b.get("body") or "")
                    and ("commit_id" not in b or raw.get("commit_id")==b["commit_id"]))
        if p=="contents_update":
            content=raw.get("content");commit=raw.get("commit")
            return (status==200 and isinstance(content,dict) and isinstance(commit,dict)
                 and content.get("path")==tail[len("contents/"):] and content.get("sha")==_git_blob(base64.b64decode(b["content"],validate=True))
                 and _sha(commit.get("sha")))
    except (KeyError,TypeError,ValueError,AttributeError):
        return False
    return False

class BridgeGitHubAdapter:
    def __init__(self,gate,*,token,intent_key,boundary=None,client_factory=httpx.Client):
        if not isinstance(token,str) or not token or not isinstance(intent_key,bytes) or len(intent_key)<32:
            raise PolicyError("github_adapter_configuration_missing")
        self.gate=gate;self._token=token;self._intent_key=intent_key;self._client_factory=client_factory
        if boundary is not None and (not isinstance(boundary,MutationBoundary) or not boundary.valid()):
            raise PolicyError("invalid_mutation_boundary")
        self.boundary=boundary
        # Existing journals with old schema must not silently start mutation
        # traffic: explicit approved schema migration/provisioning required.
        if boundary is not None:
            try:
                with self.gate._db() as db:db.execute("SELECT repo,kind,sha,operation_id,fingerprint,receipt_digest,proof_mac FROM verified_objects LIMIT 0")
            except sqlite3.Error:
                raise PolicyError("verified_object_ledger_missing") from None
        # Constructed by trusted integration only, never mutable MCP call data.
        self.gate.receipt_verifier=_receipt_verified
    @classmethod
    def from_environment(cls,token):
        """No implicit bootstrap; recovery and provisioning are separate operator roles."""
        try:
            scope=os.environ["FRIDAY_GITHUB_GATE_SCOPE"]
            generation=os.environ["FRIDAY_GITHUB_GATE_GENERATION"]
            identity=JournalIdentity(scope,generation,int(os.environ["FRIDAY_GITHUB_GATE_DEVICE"]),int(os.environ["FRIDAY_GITHUB_GATE_INODE"]))
            path=os.environ["FRIDAY_GITHUB_GATE_JOURNAL"]
            key=os.environ["FRIDAY_GITHUB_INTENT_KEY"].encode()
            gate=PersistentGate(path,scope_ref=scope,expected_identity=identity,deadline=20)
            boundary=MutationBoundary(os.environ["FRIDAY_GITHUB_ALLOWED_REPO"],
                os.environ["FRIDAY_GITHUB_DEFAULT_BRANCH"],os.environ["FRIDAY_GITHUB_REVIEW_PREFIX"],
                os.environ["FRIDAY_GITHUB_APPROVED_BASE_SHA"],os.environ["FRIDAY_GITHUB_APPROVED_BASE_TREE_SHA"])
            return cls(gate,token=token,intent_key=key,boundary=boundary)
        except (KeyError,ValueError,OSError,PolicyError):
            return DisabledGitHub()
        except Exception:
            # Missing/unavailable pinned journal must fail closed, never fall
            # back to a direct HTTP client or fresh journal.
            return DisabledGitHub()
    def _operation(self,intent):
        # HMAC avoids persisting a low-entropy sensitive body digest.
        fingerprint=hmac.new(self._intent_key,_json_bytes(intent.descriptor()),hashlib.sha256).hexdigest()
        opid=("m-"+fingerprint[:60]) if intent.method not in {"GET","HEAD"} else ("r-"+uuid.uuid4().hex)
        return Operation(intent.method,opid,fingerprint)
    def _intent(self,method,path,body=None,*,accept="application/vnd.github+json",params=None,contents_preflight=False):
        if not isinstance(method,str) or method.upper() not in _METHODS:raise PolicyError("invalid_method")
        method=method.upper()
        canonical,q=_canon_path(path)
        if params:
            for k,v in params.items():
                if not isinstance(k,str) or _CTL.search(k):raise PolicyError("invalid_github_query")
                q.append((k,str(v)))
        if len(q)>40:raise PolicyError("invalid_github_query")
        # Supported mutation routes have no semantic query inputs. Reject
        # even blank/ignored query before creating an operation identity.
        if method not in {"GET","HEAD"} and (q or "?" in path or params):
            raise PolicyError("mutation_query_not_supported")
        if body is not None:
            # Deep canonical copy prevents a caller changing data after identity.
            body=json.loads(_json_bytes(body))
        policy=_policy(method,canonical,body,boundary=self.boundary,contents_preflight=contents_preflight)
        return Intent(method,canonical,tuple(q),body,accept,policy)
    def _proof_mac(self,repo,kind,sha,op_id,fingerprint,receipt_digest):
        obj={"repo":repo,"kind":kind,"sha":sha,"operation_id":op_id,
             "fingerprint":fingerprint,"receipt_digest":receipt_digest}
        return hmac.new(self._intent_key,_json_bytes(obj),hashlib.sha256).hexdigest()
    def _proof_valid(self,db,row,repo,kind,sha):
        if row is None:return False
        if not hmac.compare_digest(row["proof_mac"],self._proof_mac(repo,kind,sha,row["operation_id"],row["fingerprint"],row["receipt_digest"])):return False
        operation=db.execute("SELECT * FROM operations WHERE operation_id=?",(row["operation_id"],)).fetchone()
        if (operation is None or operation["state"]!="complete" or operation["status"]!=201
            or operation["method"]!="POST" or operation["fingerprint"]!=row["fingerprint"]
            or operation["receipt_digest"]!=row["receipt_digest"]):return False
        receipt=self.gate._recorded(operation)
        return receipt is not None and receipt["resource"].get("sha")==sha
    def _object_verified(self,repo,kind,sha):
        if not _sha(sha):return False
        try:
            with self.gate._db() as db:
                row=db.execute("SELECT * FROM verified_objects WHERE repo=? AND kind=? AND sha=?",(repo,kind,sha)).fetchone()
                return self._proof_valid(db,row,repo,kind,sha)
        except (sqlite3.Error,ValueError,TypeError):return False
    def _remember_object(self,intent,op,outcome):
        # Only a completed exact trusted mutation receipt may establish a
        # durable semantic chain. No raw body or authorization secret stored.
        repo,_=_repo_parts(intent.path);kind=intent.policy
        receipt=outcome.recorded_receipt;sha=(outcome.resource or {}).get("sha")
        if kind not in {"tree","commit"}:return True
        if (not isinstance(receipt,dict) or receipt.get("state")!="complete"
            or outcome.status!=201 or not _sha(sha) or not isinstance(outcome.receipt_digest,str)):
            return False
        try:
            with self.gate._db() as db:
                db.execute("BEGIN IMMEDIATE");self.gate._assert_identity(db)
                row=db.execute("SELECT * FROM operations WHERE operation_id=?",(op.operation_id,)).fetchone()
                if (row is None or row["fingerprint"]!=op.fingerprint or row["receipt_digest"]!=outcome.receipt_digest
                    or row["state"]!="complete" or row["status"]!=201 or self.gate._recorded(row)!=receipt):
                    db.rollback();return False
                mac=self._proof_mac(repo,kind,sha,op.operation_id,op.fingerprint,outcome.receipt_digest)
                db.execute("INSERT OR IGNORE INTO verified_objects(repo,kind,sha,operation_id,fingerprint,receipt_digest,proof_mac) VALUES(?,?,?,?,?,?,?)",
                           (repo,kind,sha,op.operation_id,op.fingerprint,outcome.receipt_digest,mac))
                stored=db.execute("SELECT * FROM verified_objects WHERE repo=? AND kind=? AND sha=?",(repo,kind,sha)).fetchone()
                if not self._proof_valid(db,stored,repo,kind,sha):
                    db.rollback();return False
                self.gate._assert_identity(db);db.commit();return True
        except (sqlite3.Error,ValueError,TypeError):return False
    def _verify_dependencies(self,intent):
        repo,_=_repo_parts(intent.path);body=intent.body;policy=intent.policy
        if policy=="tree":
            base=body.get("base_tree")
            if base is not None and base!=self.boundary.base_tree_sha and not self._object_verified(repo,"tree",base):
                raise PolicyError("unverified_base_tree_refused")
            for item in body["tree"]:
                if item.get("type")=="tree" and item.get("sha") is not None:
                    if not self._object_verified(repo,"tree",item["sha"]):
                        raise PolicyError("unverified_child_tree_refused")
        elif policy=="commit":
            if not self._object_verified(repo,"tree",body["tree"]):
                raise PolicyError("unverified_commit_tree_refused")
            if any(parent!=self.boundary.base_commit_sha and not self._object_verified(repo,"commit",parent) for parent in body["parents"]):
                raise PolicyError("unverified_commit_parent_refused")
        elif policy=="ref_create":
            if body["sha"]!=self.boundary.base_commit_sha and not self._object_verified(repo,"commit",body["sha"]):
                raise PolicyError("unverified_ref_commit_refused")
        elif policy=="ref_update":
            if not self._object_verified(repo,"commit",body["sha"]):
                raise PolicyError("unverified_ref_commit_refused")
    def sanitize_text(self,text):
        return _sanitize_text(text,(self._token,self._intent_key.decode("utf-8",errors="ignore")))
    def sanitize_value(self,value):
        return _sanitize_value(value,self.sanitize_text)
    def source_content(self,value):
        return _source_content(value,self.sanitize_text)
    def _transport(self,permit,intent,op,*,external_url=None,limit=_RESPONSE_LIMIT):
        def io(remaining):
            deadline=time.monotonic()+remaining
            target=external_url or _API+intent.path
            headers={"Accept":intent.accept,"User-Agent":"friday-bridge"}
            if external_url is None:
                headers.update({"Authorization":"Bearer "+self._token,"X-GitHub-Api-Version":"2022-11-28"})
            timeout=httpx.Timeout(remaining,connect=min(5,remaining),pool=min(2,remaining))
            with self._client_factory(timeout=timeout,follow_redirects=False,verify=True,trust_env=False) as client:
                with client.stream(intent.method,target,headers=headers,params=None if external_url else list(intent.query),json=intent.body) as resp:
                    # Gate observes actual status/timing before costly body
                    # streaming, not only after receipt verification.
                    permit.observe_http_headers(resp.status_code,resp.headers)
                    chunks=[];total=0;complete=True
                    for chunk in resp.iter_bytes():
                        if time.monotonic()>=deadline or total+len(chunk)>limit:
                            complete=False;break
                        chunks.append(chunk);total+=len(chunk)
                    return WireResponse(resp.status_code,resp.headers,b"".join(chunks),complete,intent,op)
        return permit.run(io)
    def request(self,method,path,body=None,*,accept="application/vnd.github+json",params=None):
        try:
            intent=self._intent(method,path,body,accept=accept,params=params)
            self._verify_dependencies(intent);op=self._operation(intent)
        except PolicyError as e:return Outcome(400,"bridge",str(e))
        outcome=_bounded_outcome(self.gate.request(op,lambda permit:self._transport(permit,intent,op)))
        if intent.policy in {"tree","commit"} and (outcome.ok or outcome.source=="journal"):
            if not self._remember_object(intent,op,outcome):
                return Outcome(503,"bridge","verified_object_receipt_not_recorded",op.operation_id,op.fingerprint,
                               receipt_digest=outcome.receipt_digest,recorded_receipt=outcome.recorded_receipt)
        return outcome
    def write_file(self,repo,path,content,message,branch,expected_sha):
        # Exact update only. A caller-supplied create flag is not independent
        # path authorization. Use reviewed Git Data API branch workflow for creation.
        if not isinstance(self.boundary,MutationBoundary) or repo!=self.boundary.repo or not self.boundary.isolated(branch) or not _sha(expected_sha):
            return Outcome(400,"bridge","explicit_isolated_branch_and_expected_sha_required")
        if not isinstance(path,str) or not path or not isinstance(content,str) or not isinstance(message,str):
            return Outcome(400,"bridge","invalid_write_intent")
        target="/repos/"+repo+"/contents/"+quote(path.lstrip("/"),safe="/-._~")
        try:
            get=self._intent("GET",target,params={"ref":branch});get_op=self._operation(get)
            body={"message":message,"content":base64.b64encode(content.encode()).decode(),"branch":branch,"sha":expected_sha}
            put=self._intent("PUT",target,body,contents_preflight=True);put_op=self._operation(put)
        except PolicyError as e:return Outcome(400,"bridge",str(e))
        exact=Operation("PUT",put_op.operation_id,canonical_digest({"intent":put_op.fingerprint,"expected_sha":expected_sha}))
        return gated_put(self.gate,get_op,lambda permit:self._transport(permit,get,get_op),put_op,
                         lambda sha,permit:self._transport(permit,put,exact),
                         expected_sha=expected_sha,allow_create=False,create_access_verified=False)
    def job_log(self,repo,job_id):
        if not _REPO.fullmatch(repo):return Outcome(400,"bridge","invalid_repo")
        try:
            intent=self._intent("GET",f"/repos/{repo}/actions/jobs/{int(job_id)}/logs")
            op=self._operation(intent)
        except (PolicyError,TypeError,ValueError):return Outcome(400,"bridge","invalid_log_job")
        captured=[]
        def first(permit):
            r=self._transport(permit,intent,op,limit=_LOG_LIMIT);captured.append(r);return r
        out=self.gate.request(op,first)
        if out.source!="github" or out.status not in (301,302,303,307,308) or not captured:return _bounded_outcome(out)
        # Only an authenticated exact GitHub Actions log response can authorize
        # its signed download; second leg gated, no GitHub authorization header.
        loc=captured[0].headers.get("location","")
        try:
            u=urlsplit(loc);host=u.hostname or ""
            if (u.scheme!="https" or u.username or u.password or u.fragment or u.port not in (None,443)
                or not (host.endswith(".blob.core.windows.net") or host.endswith(".actions.githubusercontent.com"))):
                return Outcome(400,"bridge","log_redirect_not_allowed")
        except ValueError:return Outcome(400,"bridge","log_redirect_not_allowed")
        # Signed URL never returned, logged or stored; HMAC binds volatile intent.
        fingerprint=hmac.new(self._intent_key,loc.encode(),hashlib.sha256).hexdigest()
        second=Operation("GET","r-"+uuid.uuid4().hex,fingerprint)
        dl=Intent("GET","/log-download",(),None,"application/octet-stream","read")
        return _bounded_outcome(self.gate.request(second,lambda permit:self._transport(permit,dl,second,external_url=loc,limit=_LOG_LIMIT)))

_SECRET_PATTERNS=(
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"(?:sk-|gsk_)[A-Za-z0-9_-]{20,}"),
    re.compile(r"AIza[A-Za-z0-9_-]{30,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",re.S),
    re.compile(r"(?i)(?:bearer|token) +[A-Za-z0-9._~+/-]{12,}"),
    re.compile(r"(?i)(https?://[^/\s:@]+:)[^/@\s]+@"),
)
_SECRET_FIELD_NAMES={"authorization","token","accesstoken","refreshtoken","clientsecret","secret","password","privatekey","apikey","secretkey","credential","credentials","oauthsecret"}
def _sanitize_text(text,known=()):
    result=str(text)
    for secret in known:
        if isinstance(secret,str) and secret:result=result.replace(secret,"***REDACTED***")
    for pattern in _SECRET_PATTERNS:result=pattern.sub("***REDACTED***",result)
    return result
def _source_content(value,sanitize):
    # Never present transformed bytes as an exact Git source preimage.
    if not isinstance(value,dict) or value.get("encoding")!="base64" or not isinstance(value.get("content"),str):
        return None,"unsupported_source_encoding",None
    sha=value.get("sha")
    if not _sha(sha):return None,"source_sha_unavailable",None
    try:
        raw=base64.b64decode("".join(value["content"].split()),validate=True)
    except (ValueError,TypeError):
        return None,"invalid_source_encoding",sha
    if _git_blob(raw)!=sha:return None,"source_sha_mismatch",sha
    try:decoded=raw.decode("utf-8")
    except UnicodeError:return None,"binary_source_unavailable",sha
    if sanitize(decoded)!=decoded:return None,"redacted_source_unavailable",sha
    return decoded,"exact_verified",sha
def _sanitize_value(value,sanitize):
    if isinstance(value,str):return sanitize(value)
    if isinstance(value,list):return [_sanitize_value(x,sanitize) for x in value]
    if isinstance(value,dict):
        result={}
        for key,item in value.items():
            safe_key=sanitize(str(key))
            normalized=re.sub(r"[^a-z0-9]","",str(key).lower())
            if normalized in _SECRET_FIELD_NAMES:
                result[safe_key]="***REDACTED***"
            elif key=="content" and value.get("encoding")=="base64":
                decoded,status,sha=_source_content(value,sanitize)
                if status=="exact_verified":
                    result[safe_key]=item
                else:
                    result[safe_key]=None
                    result["content_status"]=status
                    result["original_git_blob_sha"]=sha
                    result["content_exact"]=False
            else:result[safe_key]=_sanitize_value(item,sanitize)
        if value.get("encoding")=="base64" and "content" in value:
            decoded,status,sha=_source_content(value,sanitize)
            if status!="exact_verified":
                # Final override: an upstream object cannot overwrite the
                # explicit redaction/unavailable metadata through key order.
                result["content"]=None
                result["content_status"]=status
                result["original_git_blob_sha"]=sha
                result["content_exact"]=False
        return result
    return value

class DisabledGitHub:
    def sanitize_text(self,text):return _sanitize_text(text)
    def sanitize_value(self,value):return _sanitize_value(value,self.sanitize_text)
    def source_content(self,value):return _source_content(value,self.sanitize_text)
    def request(self,*args,**kwargs):return Outcome(503,"bridge","github_gate_configuration_or_journal_unavailable")
    def write_file(self,*args,**kwargs):return self.request()
    def job_log(self,*args,**kwargs):return self.request()

def _bounded_outcome(result):
    if result.ok and isinstance(result.response,WireResponse) and not result.response.complete:
        return Outcome(503,"bridge","response_incomplete",result.operation_id,result.fingerprint,
                       receipt_digest=result.receipt_digest,recorded_receipt=result.recorded_receipt)
    return result

def result_metadata(result):
    """Only bounded synthetic status/reason and exact safe receipt metadata."""
    return result.metadata()

def complete_response(result):
    if result.ok and isinstance(result.response,WireResponse) and result.response.complete:
        return result.response
    return None
