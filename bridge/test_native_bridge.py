"""Exact candidate real server/extra MCP async wrappers, synthetic fake HTTP only."""
import asyncio,base64,hashlib,importlib.util,json,os,pathlib,sys,tempfile,threading,time,types,unittest
from unittest.mock import patch
import httpx
from github_adapter import BridgeGitHubAdapter,DisabledGitHub,MutationBoundary,_git_blob,_git_tree_sha
from persistent_gate import PersistentGate,canonical_digest,Operation

ROOT=pathlib.Path(__file__).parent
REPO="fixture-owner/fixture-repo";API="https://api.github.com/repos/"+REPO
KEY=b"synthetic-fixture-intent-key-00000000000000000"
TOKEN="synthetic-fixture-not-a-real-token"
SHA="a"*40;PROOF=canonical_digest({"fixture":"trusted proof"})
class FakeMCP:
    def __init__(self,*args,**kw):self.settings=types.SimpleNamespace();self.tools={}
    def tool(self,*args,**kw):
        def register(f):self.tools[f.__name__]=f;return f
        return register
class TransportSecuritySettings:
    def __init__(self,**kw):pass
def load_server(adapter):
    names=("mcp","mcp.server","mcp.server.fastmcp","mcp.server.transport_security")
    mods={n:types.ModuleType(n) for n in names}
    mods["mcp.server.fastmcp"].FastMCP=FakeMCP
    mods["mcp.server.transport_security"].TransportSecuritySettings=TransportSecuritySettings
    with patch.dict(sys.modules,mods),patch.object(BridgeGitHubAdapter,"from_environment",return_value=adapter):
        spec=importlib.util.spec_from_file_location("bridge_server_fixture",ROOT/"server.py")
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    assert module.GITHUB_ADAPTER is adapter
    return module

def raw_body(result):
    return json.loads(result.split("\n",1)[1])
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=pathlib.Path(self.tmp.name)/"journal.sqlite"
        self.calls=[];self.client_options=[];self.handler=None;self.wall=[1000.]
        self.g=PersistentGate(self.path,bootstrap=True,wall=lambda:self.wall[0],deadline=1.,fallback=2,
            recovery_verifier=lambda e:e.get("proof_digest")==PROOF and e.get("operator_ref")=="fixture")
        def handler(req):
            self.calls.append((req.method,str(req.url),req.headers.get("Authorization"),req.headers.get("Accept")))
            assert req.url.host=="api.github.com" or req.url.host=="fixture.blob.core.windows.net"
            assert self.handler is not None
            return self.handler(req)
        def factory(**kw):
            self.client_options.append(kw)
            return httpx.Client(transport=httpx.MockTransport(handler),**kw)
        self.factory=factory
        self.boundary=MutationBoundary(REPO,"main","dot/",SHA,SHA)
        self.adapter=BridgeGitHubAdapter(self.g,token=TOKEN,intent_key=KEY,boundary=self.boundary,client_factory=factory)
        self.server=load_server(self.adapter)
        self.server.GITHUB_REPO=REPO
        self.tools=self.server.mcp.tools
        self.assertIn("github_api",self.tools);self.assertIn("github_list_prs",self.tools)
    def tearDown(self):self.tmp.cleanup()
    def call(self,name,*args,**kwargs):
        return asyncio.run(self.tools[name](*args,**kwargs))
    def request_json(self,req):
        return json.loads(req.content)
    def test_01_shared_native_and_extra_reads(self):
        self.handler=lambda r:httpx.Response(200,json={"fixture":"read"})
        self.assertEqual(self.call("github_list_prs"),{"fixture":"read"})
        self.assertEqual(raw_body(self.call("github_api","GET","/rate_limit")),{"fixture":"read"})
        self.assertEqual(len(self.calls),2)
        self.assertTrue(all(c[2]=="Bearer "+TOKEN for c in self.calls))
        self.assertTrue(all(x["follow_redirects"] is False and x["verify"] is True and x["trust_env"] is False for x in self.client_options))
    def test_02_pr_create_exact_body_and_duplicate(self):
        def handler(r):
            b=self.request_json(r)
            return httpx.Response(201,json={"id":101,"number":11,"url":API+"/pulls/11",
              "title":b["title"],"body":b["body"],"head":{"ref":b["head"]},"base":{"ref":b["base"]}})
        self.handler=handler
        a=self.call("github_create_pr","Review","Fixture","dot/branch","main")
        b=self.call("github_create_pr","Review","Fixture","dot/branch","main")
        self.assertEqual(a["number"],11);self.assertEqual(b["source"],"journal")
        self.assertEqual(b["recorded_receipt"]["resource"],{"id":101,"number":11})
        self.assertEqual(len(self.calls),1)
    def test_03_issue_comment_normal_workflow(self):
        self.handler=lambda r:httpx.Response(201,json={"id":9,"url":API+"/issues/comments/9","issue_url":API+"/issues/4","body":self.request_json(r)["body"]})
        self.assertEqual(self.call("github_comment_pr",4,"review fixture")["id"],9)
        dup=self.call("github_comment_pr",4,"review fixture")
        self.assertEqual(dup["source"],"journal");self.assertEqual(len(self.calls),1)
    def test_04_git_blob_exact_and_raw_duplicate_visible(self):
        expected=_git_blob(b"synthetic source")
        self.handler=lambda r:httpx.Response(201,json={"sha":expected,"url":API+"/git/blobs/"+expected})
        body=json.dumps({"content":"synthetic source","encoding":"utf-8"})
        a=self.call("github_api","POST",f"/repos/{REPO}/git/blobs",body)
        b=self.call("github_api","POST",f"/repos/{REPO}/git/blobs",body)
        self.assertEqual(raw_body(a)["sha"],expected)
        self.assertTrue(b.startswith("HTTP 409"))
        self.assertEqual(raw_body(b)["source"],"journal");self.assertEqual(len(self.calls),1)
    def test_05_git_tree_and_commit_identity(self):
        entries=[{"path":"a.py","mode":"100644","type":"blob","sha":SHA}]
        tree=_git_tree_sha(entries);commit="b"*40
        def handler(r):
            body=self.request_json(r)
            if r.url.path.endswith("/git/trees"):
                return httpx.Response(201,json={"sha":tree,"url":API+"/git/trees/"+tree,"tree":entries,"truncated":False})
            return httpx.Response(201,json={"sha":commit,"url":API+"/git/commits/"+commit,"message":body["message"],"tree":{"sha":body["tree"]},"parents":[{"sha":SHA}]})
        self.handler=handler
        a=self.call("github_api","POST",f"/repos/{REPO}/git/trees",json.dumps({"base_tree":SHA,"tree":entries}))
        b=self.call("github_api","POST",f"/repos/{REPO}/git/commits",json.dumps({"message":"fixture","tree":tree,"parents":[SHA]}))
        self.assertEqual(raw_body(a)["sha"],tree);self.assertEqual(raw_body(b)["sha"],commit)
    def test_06_git_ref_create_and_nonforce_update(self):
        entries=[{"path":"a.py","mode":"100644","type":"blob","sha":SHA}]
        tree=_git_tree_sha(entries);commit="b"*40
        def handler(r):
            b=self.request_json(r)
            if r.url.path.endswith("/git/trees"):
                return httpx.Response(201,json={"sha":tree,"url":API+"/git/trees/"+tree,"tree":entries})
            if r.url.path.endswith("/git/commits"):
                return httpx.Response(201,json={"sha":commit,"url":API+"/git/commits/"+commit,"message":b["message"],"tree":{"sha":tree},"parents":[{"sha":SHA}]})
            ref=b.get("ref","refs/heads/dot/fixture")
            return httpx.Response(201 if r.method=="POST" else 200,json={"ref":ref,"url":API+"/git/"+ref,"object":{"sha":b["sha"]}})
        self.handler=handler
        a=self.call("github_api","POST",f"/repos/{REPO}/git/refs",json.dumps({"ref":"refs/heads/dot/fixture","sha":SHA}))
        self.assertEqual(raw_body(a)["object"]["sha"],SHA)
        self.call("github_api","POST",f"/repos/{REPO}/git/trees",json.dumps({"base_tree":SHA,"tree":entries}))
        self.call("github_api","POST",f"/repos/{REPO}/git/commits",json.dumps({"message":"fixture","tree":tree,"parents":[SHA]}))
        b=self.call("github_api","PATCH",f"/repos/{REPO}/git/refs/heads/dot/fixture",json.dumps({"sha":commit,"force":False}))
        self.assertEqual(raw_body(b)["object"]["sha"],commit)
        self.assertEqual(len(self.calls),4)
    def test_07_pr_update_and_review(self):
        def handler(r):
            b=self.request_json(r)
            if r.method=="PATCH":
                return httpx.Response(200,json={"id":20,"number":6,"url":API+"/pulls/6","title":b["title"]})
            return httpx.Response(200,json={"id":22,"pull_request_url":API+"/pulls/6","state":"COMMENTED","body":b["body"]})
        self.handler=handler
        self.assertEqual(raw_body(self.call("github_api","PATCH",f"/repos/{REPO}/pulls/6",json.dumps({"title":"fixture change"})))["number"],6)
        self.assertEqual(raw_body(self.call("github_api","POST",f"/repos/{REPO}/pulls/6/reviews",json.dumps({"body":"fixture review","event":"COMMENT"})))["state"],"COMMENTED")
    def test_08_issue_create_update(self):
        def handler(r):
            b=self.request_json(r)
            return httpx.Response(201 if r.method=="POST" else 200,json={"id":22,"number":6,"url":API+"/issues/6",**b})
        self.handler=handler
        self.assertEqual(raw_body(self.call("github_api","POST",f"/repos/{REPO}/issues",json.dumps({"title":"fixture","body":"test"})))["number"],6)
        self.assertEqual(raw_body(self.call("github_api","PATCH",f"/repos/{REPO}/issues/6",json.dumps({"state":"closed"})))["state"],"closed")
    def test_09_unsupported_mutation_and_force_ref_denied(self):
        for method,path,body in [
          ("PATCH",f"/repos/{REPO}/git/refs/heads/dot/fixture",{"sha":SHA,"force":True}),
          ("PATCH",f"/repos/{REPO}/git/refs/heads/main",{"sha":SHA,"force":False}),
          ("PUT",f"/repos/{REPO}/pulls/1/merge",{}),
          ("PUT",f"/repos/{REPO}/contents/a.py",{"content":"eA=="}),
          ("DELETE",f"/repos/{REPO}/git/refs/heads/dot/fixture",{}),
        ]:
            self.assertTrue(self.call("github_api",method,path,json.dumps(body)).startswith("HTTP 400"))
        self.assertEqual(self.calls,[])
    def test_10_direct_pr_diff_and_permission_latch_shared(self):
        self.handler=lambda r:httpx.Response(403,text="fixture private error marker")
        a=self.call("github_get_pr_diff",4)
        self.assertTrue(a.startswith("HTTP 403"));self.assertNotIn("fixture private error marker",a)
        b=self.call("github_api","GET","/rate_limit")
        self.assertEqual(raw_body(b)["reason"],"held_permission")
        self.assertEqual(self.calls[0][3],"application/vnd.github.v3.diff");self.assertEqual(len(self.calls),1)
    def test_11_log_redirect_second_gate_no_auth_and_stop_at_429(self):
        def handler(r):
            p=r.url.path
            if p.endswith("/jobs"):
                return httpx.Response(200,json={"jobs":[{"id":1,"name":"one"},{"id":2,"name":"two"},{"id":3,"name":"three"}]})
            if p.endswith("/jobs/1/logs"):
                return httpx.Response(302,headers={"Location":"https://fixture.blob.core.windows.net/log?sig=synthetic-not-real"})
            if r.url.host=="fixture.blob.core.windows.net":
                self.assertIsNone(r.headers.get("Authorization"));return httpx.Response(200,text="fixture log response")
            if p.endswith("/jobs/2/logs"):
                return httpx.Response(429,headers={"Retry-After":"10"},text="private fixture")
            self.fail("unexpected log request")
        self.handler=handler
        out=self.call("github_run_logs",REPO,1,tail_lines=10)
        self.assertIn("fixture log response",out);self.assertIn("HTTP 429",out)
        self.assertNotIn("synthetic-not-real",out);self.assertNotIn("private fixture",out)
        self.assertEqual(len(self.calls),4)
        self.assertEqual(raw_body(self.call("github_api","GET","/rate_limit"))["reason"],"held_quota")
        self.assertEqual(len(self.calls),4)
    def test_12_unapproved_log_redirect_denied_no_token_hop(self):
        self.handler=lambda r:httpx.Response(200,json={"jobs":[{"id":1,"name":"one"}]}) if r.url.path.endswith("/jobs") else httpx.Response(302,headers={"Location":"https://evil.invalid/path"})
        out=self.call("github_run_logs",REPO,1)
        self.assertIn("log_redirect_not_allowed",out);self.assertEqual(len(self.calls),2)
    def test_13_read_file_and_runs(self):
        def handler(r):
            if r.url.path.endswith("/contents/a.py"):
                return httpx.Response(200,json={"encoding":"base64","content":base64.b64encode(b"fixture source").decode(),"sha":_git_blob(b"fixture source")})
            return httpx.Response(200,json={"total_count":1,"workflow_runs":[{"id":3,"head_sha":"a"*40,"status":"queued"}]})
        self.handler=handler
        self.assertEqual(self.call("github_read_file",REPO,"a.py","dot/fixture"),"fixture source")
        x=self.call("github_list_runs",REPO)
        self.assertEqual(x["runs"][0]["id"],3)
        self.assertEqual(self.call("github_list_actions")["total_count"],1)
    def test_14_guarded_put_existing_preimage_and_duplicate_no_get(self):
        def handler(r):
            if r.method=="GET":return httpx.Response(200,json={"sha":SHA})
            b=self.request_json(r);self.assertEqual(b["sha"],SHA);self.assertEqual(b["branch"],"dot/fixture")
            return httpx.Response(200,json={"content":{"path":"a.py","sha":_git_blob(base64.b64decode(b["content"]))},"commit":{"sha":"b"*40}})
        self.handler=handler
        a=self.call("github_write_file",REPO,"a.py","fixture","message","dot/fixture",SHA)
        self.assertTrue(a.startswith("HTTP 200"))
        b=self.call("github_write_file",REPO,"a.py","fixture","message","dot/fixture",SHA)
        self.assertEqual(raw_body(b)["source"],"journal");self.assertEqual(len(self.calls),2)
    def test_15_guarded_put_missing_or_default_branch_denied(self):
        for branch,sha in (("main",SHA),("",SHA),("dot/fixture","")):
            out=self.call("github_write_file",REPO,"a.py","fixture","message",branch,sha)
            self.assertTrue(out.startswith("HTTP 400"))
        self.assertEqual(self.calls,[])
    def test_16_guarded_put_404_no_create(self):
        self.handler=lambda r:httpx.Response(404,text="private fixture")
        out=self.call("github_write_file",REPO,"a.py","fixture","message","dot/fixture",SHA)
        self.assertTrue(out.startswith("HTTP 404"));self.assertEqual(len(self.calls),1)
    def test_17_guarded_put_200_exhaustion_no_put(self):
        self.handler=lambda r:httpx.Response(200,json={"sha":SHA},headers={"x-ratelimit-remaining":"0","x-ratelimit-reset":"1100"})
        out=self.call("github_write_file",REPO,"a.py","fixture","message","dot/fixture",SHA)
        self.assertEqual(raw_body(out)["reason"],"held_quota");self.assertEqual(len(self.calls),1)
    def test_18_shape_only_wrong_receipt_ambiguous_no_replay(self):
        self.handler=lambda r:httpx.Response(201,json={"sha":SHA,"url":API+"/git/blobs/"+SHA})
        body=json.dumps({"content":"fixture","encoding":"utf-8"})
        out=self.call("github_api","POST",f"/repos/{REPO}/git/blobs",body)
        self.assertEqual(raw_body(out)["reason"],"mutation_success_identity_unverified")
        second=self.call("github_api","POST",f"/repos/{REPO}/git/blobs",body)
        self.assertEqual(raw_body(second)["reason"],"operation_reconciliation_required")
        self.assertEqual(len(self.calls),1)
    def test_19_path_external_or_ambiguous_denied(self):
        for path in ("https://evil.invalid/path","//evil.invalid/path","/repos/x/y/../secrets","/repos/x/y/%2e%2e/secrets","/repos/x/y/%252e%252e","/repos/x/y/%5csecret"):
            self.assertTrue(self.call("github_api","GET",path).startswith("HTTP 400"),path)
        self.assertEqual(self.calls,[])
    def test_20_raw_redirect_never_follows(self):
        self.handler=lambda r:httpx.Response(302,headers={"Location":"https://evil.invalid/path?secret=fixture"})
        out=self.call("github_api","GET","/rate_limit")
        self.assertTrue(out.startswith("HTTP 302"));self.assertNotIn("evil.invalid",out);self.assertEqual(len(self.calls),1)
    def test_21_read_response_too_large_not_fresh_success(self):
        self.handler=lambda r:httpx.Response(200,content=b"x"*(4*1024*1024+1))
        out=self.call("github_api","GET","/rate_limit")
        self.assertTrue(out.startswith("HTTP 503"));self.assertEqual(raw_body(out)["reason"],"response_incomplete")
    def test_22_header_observation_before_stalled_body(self):
        started=threading.Event();release=threading.Event();g=self.g
        class Stall(httpx.SyncByteStream):
            def __iter__(self):
                started.set();release.wait(3);yield b'{"fixture":true}'
        g.deadline=.12
        self.handler=lambda r:httpx.Response(201,headers={"x-ratelimit-remaining":"0","x-ratelimit-reset":"1100"},stream=Stall())
        body=json.dumps({"content":"fixture","encoding":"utf-8"})
        try:
            out=self.call("github_api","POST",f"/repos/{REPO}/git/blobs",body)
            self.assertTrue(started.is_set());self.assertEqual(raw_body(out)["reason"],"transport_outcome_unknown")
            import sqlite3
            with sqlite3.connect(self.path) as db:
                self.assertEqual(db.execute("SELECT post_reconcile_hold,post_reconcile_until FROM gate").fetchone(),("quota",1100.))
            self.assertEqual(raw_body(self.call("github_api","GET","/rate_limit"))["reason"],"held_mutation_reconciliation")
        finally: release.set()
    def test_23_git_push_subprocess_not_invoked(self):
        self.server._run_cmd=lambda *a,**k:self.fail("git subprocess bypass")
        out=self.call("git_push","dot/fixture")
        self.assertTrue(out.startswith("HTTP 503"));self.assertIn("legacy_git_push_not_fenced",out)
    def test_24_disabled_configuration_fails_closed(self):
        server=load_server(DisabledGitHub())
        out=asyncio.run(server.mcp.tools["github_api"]("GET","/rate_limit"))
        self.assertTrue(out.startswith("HTTP 503"));self.assertEqual(raw_body(out)["reason"],"github_gate_configuration_or_journal_unavailable")
        self.assertEqual(self.calls,[])
    def test_25_raw_api_error_body_never_returned(self):
        self.handler=lambda r:httpx.Response(403,text="private fixture body marker")
        out=self.call("github_api","GET","/rate_limit")
        self.assertTrue(out.startswith("HTTP 403"));self.assertNotIn("private fixture body marker",out)

    def test_26_root_contents_directory_listing(self):
        self.handler=lambda r:httpx.Response(200,json=[{"type":"file","path":"a.py"}])
        self.assertEqual(self.call("github_read_file",REPO,""),"Directory:\nfile: a.py")
        self.assertTrue(self.calls[0][1].endswith("/contents"))

    def test_27_mutation_query_rejected_before_identity_or_transport(self):
        def handler(r):
            b=self.request_json(r);return httpx.Response(201,json={"id":9,"url":API+"/issues/comments/9","issue_url":API+"/issues/4","body":b["body"]})
        self.handler=handler
        path=f"/repos/{REPO}/issues/4/comments";body=json.dumps({"body":"fixture identical"})
        self.assertTrue(self.call("github_api","POST",path,body).startswith("HTTP 201"))
        for suffix in ("?x=ignored","?x=","?"):
            out=self.call("github_api","POST",path+suffix,body)
            self.assertEqual(raw_body(out)["reason"],"mutation_query_not_supported")
        self.assertEqual(len(self.calls),1)
    def test_28_success_redaction_native_and_extra_preserves_sha_ref(self):
        shaped="ghp_"+"X"*30
        payload={"token":"private fixture arbitrary value","nested":{"credential":TOKEN,"message":KEY.decode()+shaped},
                 "sha":SHA,"ref":"refs/heads/dot/fixture","legitimate":"ordinary"}
        self.handler=lambda r:httpx.Response(200,json=payload)
        a=self.call("github_list_prs");b=raw_body(self.call("github_api","GET","/rate_limit"))
        for out in (a,b):
            rendered=json.dumps(out)
            self.assertNotIn(TOKEN,rendered);self.assertNotIn(KEY.decode(),rendered);self.assertNotIn(shaped,rendered)
            self.assertNotIn("private fixture arbitrary value",rendered)
            self.assertEqual(out["sha"],SHA);self.assertEqual(out["ref"],"refs/heads/dot/fixture")
            self.assertEqual(out["legitimate"],"ordinary")
    def test_29_content_redaction_not_mutated_exact_base64(self):
        raw=("fixture "+TOKEN+" ghp_"+"Y"*30).encode();sha=_git_blob(raw)
        encoded=base64.b64encode(raw).decode()
        self.handler=lambda r:httpx.Response(200,json={"encoding":"base64","content":encoded,"sha":sha})
        out=raw_body(self.call("github_api","GET",f"/repos/{REPO}/contents/a.py"))
        self.assertIsNone(out["content"]);self.assertEqual(out["original_git_blob_sha"],sha)
        self.assertEqual(out["content_status"],"redacted_source_unavailable")
        self.assertFalse(out["content_exact"]);self.assertNotIn(encoded,json.dumps(out))
        out=json.loads(self.call("github_read_file",REPO,"a.py"))
        self.assertEqual(out["reason"],"redacted_source_unavailable");self.assertFalse(out["content_exact"])
    def test_30_safe_content_exact_and_mismatch_refused(self):
        raw=b"fixture safe exact source";encoded=base64.b64encode(raw).decode();sha=_git_blob(raw)
        self.handler=lambda r:httpx.Response(200,json={"encoding":"base64","content":encoded,"sha":sha})
        out=raw_body(self.call("github_api","GET",f"/repos/{REPO}/contents/a.py"))
        self.assertEqual(out["content"],encoded);self.assertEqual(out["sha"],sha)
        self.assertEqual(self.call("github_read_file",REPO,"a.py"),raw.decode())
        self.handler=lambda r:httpx.Response(200,json={"encoding":"base64","content":encoded,"sha":"f"*40})
        out=raw_body(self.call("github_api","GET",f"/repos/{REPO}/contents/a.py"))
        self.assertIsNone(out["content"]);self.assertEqual(out["content_status"],"source_sha_mismatch")
    def test_31_diff_and_log_success_redact_known_credential(self):
        text="fixture "+TOKEN+" "+"sk-"+"A"*30
        def handler(r):
            if r.url.path.endswith("/jobs"):
                return httpx.Response(200,json={"jobs":[{"id":1,"name":TOKEN}]})
            return httpx.Response(200,text=text)
        self.handler=handler
        for out in (self.call("github_get_pr_diff",4),self.call("github_run_logs",REPO,1)):
            self.assertNotIn(TOKEN,out);self.assertNotIn("sk-"+"A"*30,out)
            self.assertIn("REDACTED",out)
    def test_32_mutation_repo_and_default_branch_boundary(self):
        boundary=MutationBoundary(REPO,"dot/trunk","dot/",SHA,SHA)
        adapter=BridgeGitHubAdapter(self.g,token=TOKEN,intent_key=KEY,boundary=boundary,client_factory=self.factory)
        for method,path,body in [
            ("POST",f"/repos/other-owner/other-repo/issues",{"title":"other"}),
            ("POST",f"/repos/{REPO}/git/refs",{"ref":"refs/heads/dot/trunk","sha":SHA}),
            ("PATCH",f"/repos/{REPO}/git/refs/heads/dot/trunk",{"sha":SHA,"force":False}),
            ("POST",f"/repos/{REPO}/git/refs",{"ref":"refs/heads/unreviewed","sha":SHA}),
            ("PATCH",f"/repos/{REPO}/git/refs/heads/trunk",{"sha":SHA,"force":False}),
        ]:
            self.assertEqual(adapter.request(method,path,body).status,400)
        self.assertEqual(self.calls,[])
    def test_33_missing_mutation_policy_read_only(self):
        adapter=BridgeGitHubAdapter(self.g,token=TOKEN,intent_key=KEY,client_factory=self.factory)
        self.assertEqual(adapter.request("POST",f"/repos/{REPO}/issues",{"title":"fixture"}).reason,"mutation_policy_not_configured")
        self.assertEqual(self.calls,[])
        self.handler=lambda r:httpx.Response(200,json={"fixture":"read"})
        self.assertTrue(adapter.request("GET","/rate_limit").ok)
    def test_34_nested_tree_and_unverified_commit_ref_denied(self):
        for method,path,body,expected in [
            ("POST",f"/repos/{REPO}/git/trees",{"tree":[{"path":"Forge/file.py","mode":"100644","type":"blob","sha":SHA}]},"unverified_nested_tree_path_refused"),
            ("POST",f"/repos/{REPO}/git/trees",{"tree":[{"path":"Forge","mode":"040000","type":"tree","sha":SHA}]},"unverified_child_tree_refused"),
            ("POST",f"/repos/{REPO}/git/commits",{"message":"fixture","tree":SHA,"parents":[SHA]},"unverified_commit_tree_refused"),
            ("PATCH",f"/repos/{REPO}/git/refs/heads/dot/fixture",{"sha":"b"*40,"force":False},"unverified_ref_commit_refused"),
        ]:
            self.assertEqual(raw_body(self.call("github_api",method,path,json.dumps(body)))["reason"],expected)
        self.assertEqual(self.calls,[])
    def test_35_verified_child_tree_to_commit_to_ref_across_reopen(self):
        child_entries=[{"path":"file.py","mode":"100644","type":"blob","sha":SHA}]
        child=_git_tree_sha(child_entries)
        parent_entries=[{"path":"Forge","mode":"040000","type":"tree","sha":child}]
        parent=_git_tree_sha(parent_entries);commit="b"*40
        def handler(r):
            b=self.request_json(r)
            if r.url.path.endswith("/git/trees"):
                entries=b["tree"];sha=_git_tree_sha(entries)
                return httpx.Response(201,json={"sha":sha,"url":API+"/git/trees/"+sha,"tree":entries})
            if r.url.path.endswith("/git/commits"):
                return httpx.Response(201,json={"sha":commit,"url":API+"/git/commits/"+commit,"message":b["message"],"tree":{"sha":b["tree"]},"parents":[{"sha":SHA}]})
            return httpx.Response(200,json={"ref":"refs/heads/dot/fixture","url":API+"/git/refs/heads/dot/fixture","object":{"sha":b["sha"]}})
        self.handler=handler
        first=self.call("github_api","POST",f"/repos/{REPO}/git/trees",json.dumps({"tree":child_entries}))
        self.assertEqual(raw_body(first)["sha"],child)
        reopened=PersistentGate(self.path,expected_identity=self.g.identity,wall=lambda:self.wall[0],deadline=1.)
        adapter=BridgeGitHubAdapter(reopened,token=TOKEN,intent_key=KEY,boundary=self.boundary,client_factory=self.factory)
        second=adapter.request("POST",f"/repos/{REPO}/git/trees",{"tree":parent_entries})
        self.assertTrue(second.ok);self.assertEqual(second.resource["sha"],parent)
        co=adapter.request("POST",f"/repos/{REPO}/git/commits",{"message":"fixture","tree":parent,"parents":[SHA]})
        self.assertTrue(co.ok)
        ref=adapter.request("PATCH",f"/repos/{REPO}/git/refs/heads/dot/fixture",{"sha":commit,"force":False})
        self.assertTrue(ref.ok);self.assertEqual(len(self.calls),4)
    def test_36_tampered_child_tree_proof_refused(self):
        import sqlite3
        entries=[{"path":"file.py","mode":"100644","type":"blob","sha":SHA}];tree=_git_tree_sha(entries)
        self.handler=lambda r:httpx.Response(201,json={"sha":tree,"url":API+"/git/trees/"+tree,"tree":entries})
        self.assertTrue(self.adapter.request("POST",f"/repos/{REPO}/git/trees",{"tree":entries}).ok)
        with sqlite3.connect(self.path) as db:db.execute("UPDATE verified_objects SET proof_mac=?",("a"*64,))
        out=self.adapter.request("POST",f"/repos/{REPO}/git/trees",{"tree":[{"path":"Forge","mode":"040000","type":"tree","sha":tree}]})
        self.assertEqual(out.reason,"unverified_child_tree_refused");self.assertEqual(len(self.calls),1)
    def test_37_wrong_tree_receipt_cannot_prove_commit(self):
        entries=[{"path":"file.py","mode":"100644","type":"blob","sha":SHA}];tree=_git_tree_sha(entries)
        wrong=[{"path":"file.py","mode":"100644","type":"blob","sha":"b"*40}]
        self.handler=lambda r:httpx.Response(201,json={"sha":tree,"url":API+"/git/trees/"+tree,"tree":wrong})
        out=self.adapter.request("POST",f"/repos/{REPO}/git/trees",{"tree":entries})
        self.assertFalse(out.ok)
        refused=self.adapter.request("POST",f"/repos/{REPO}/git/commits",{"message":"fixture","tree":tree,"parents":[SHA]})
        self.assertEqual(refused.reason,"unverified_commit_tree_refused");self.assertEqual(len(self.calls),1)

    def test_38_ignored_comment_body_field_refused(self):
        self.handler=lambda r:httpx.Response(201,json={"id":9,"url":API+"/issues/comments/9","issue_url":API+"/issues/4","body":self.request_json(r)["body"]})
        path=f"/repos/{REPO}/issues/4/comments"
        self.assertTrue(self.call("github_api","POST",path,json.dumps({"body":"fixture"})).startswith("HTTP 201"))
        out=self.call("github_api","POST",path,json.dumps({"body":"fixture","ignored":"x"}))
        self.assertEqual(raw_body(out)["reason"],"unsupported_mutation_fields")
        self.assertEqual(len(self.calls),1)
    def test_39_unverified_base_tree_refused(self):
        out=self.adapter.request("POST",f"/repos/{REPO}/git/trees",
            {"base_tree":"f"*40,"tree":[{"path":"a.py","mode":"100644","type":"blob","sha":SHA}]})
        self.assertEqual(out.reason,"unverified_base_tree_refused")
        self.assertEqual(self.calls,[])

if __name__=="__main__":unittest.main(verbosity=2)
