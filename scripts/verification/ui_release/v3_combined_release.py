#!/usr/bin/env python3
"""V3 combined source+UI offline release gate. No production stage or apply."""
import argparse
import hashlib
import io
import json
import re
import stat
import sys
from pathlib import Path
from zipfile import ZipFile
import ui_successor_release as ui
from preflight import require, safe_path, sha256
from successor_release import blob_hash, tree_hash, regular, check_run, check_compare

SOURCE="38113668196394b709db22538ebb128fa0f29c6c"
PACKAGE_CI="8034e7fbfec27e12920d105b27c6808b37f56d32"
PACKAGE_RUN=51125104975
BUNDLE_ID=17575358845
BUNDLE_SHA="caf7339a43fe67c9d95788894ca2793c90441063c185bd9b5f3caa2f263f473a"
INNER_SHA="27c49da971446cd973a888089bd5870de84f73a45a3a1538707bb69881b12994"
SOURCE_MANIFEST_SHA="753a71e402f7f5a71694003dfcb4714c6688773240620e941d121283297cda1d"
TREE_SHA="f4191ac4afd82a72115ee32208d7994ed6f6827f"
SOURCE_COUNT=578
ROOT="FRIDAY/src/friday"
WORKFLOW=".github/workflows/voice-startup-regressions.yml"
OUTER_ENTRIES={"friday-runtime-source.zip","friday-runtime-manifest.json","friday-source-revision.txt"}
MAX_BUNDLE_BYTES=30*1024*1024
MAX_PACKAGE_BYTES=100*1024*1024
UI_PROOF={"source_revision":ui.SOURCE,"git_tree_sha1":"85c1d3987af10bb33ec185027b04c9302e06212c","export_artifact_id":ui.EXPORT_ID,"export_sha256":ui.EXPORT_SHA,"provenance_artifact_id":ui.PROVENANCE_ID,"provenance_sha256":ui.PROVENANCE_SHA}
AFTER_UI_DELTA=["FRIDAY/src/friday/agent/specialist_result_reads.py","FRIDAY/src/friday/api/chat_history_lookup.py","FRIDAY/src/friday/api/server.py","FRIDAY/tests/test_live_owner_http_snapshots.py","FRIDAY/tests/test_live_owner_nine_read_plan.py","docs/verification/OWNER_LIVE_SPECIALIST_READ_ACCEPTANCE.md"]
AFTER_API_DELTA=AFTER_UI_DELTA+ui.EXPECTED_UI_DELTA
OLD_PLAN_SHA="313908e40e19884bc1551b9a86882d206c4d046bfcf84a7ba7ddcaafed090609"
OLD_TREE="be4453c1edc9e22dc9cd3618ddb654a2ae7df16b"
OLD_MANIFEST="d31a8c5e49baa93b4c50e0efb3ae883491e190314a76b5235d25c73928d63468"
OLD_SPECIALIST_SHA="f684476fb5b2bfda1e152639317b3d5fe7f268dcc8df742c80177d8f8dc5ec61"
SERVER_SHA="e739baa78c78fff88c64981c5c13225892bda779404210d9cc7e38c43903cb10"
RUNTIME_DELTA={"api/server.py","agent/specialist_result_reads.py","api/chat_history_lookup.py"}
def package_files(bundle,meta,run,comparisons):
    require(meta.get("id")==BUNDLE_ID and meta.get("name")=="friday-runtime-source-"+SOURCE,"wrong source bundle identity")
    require(meta.get("expired") is False and meta.get("digest")=="sha256:"+BUNDLE_SHA,"bundle metadata mismatch")
    link=meta.get("workflow_run")or{}
    require(link.get("id")==PACKAGE_RUN and link.get("head_sha")==PACKAGE_CI,"wrong source artifact run")
    check_run(run,PACKAGE_RUN,PACKAGE_CI)
    require(len(comparisons)==3,"missing comparisons")
    check_compare(comparisons[0],SOURCE,PACKAGE_CI,[WORKFLOW])
    check_compare(comparisons[1],ui.SOURCE,SOURCE,AFTER_UI_DELTA)
    check_compare(comparisons[2],ui.API_REV,SOURCE,AFTER_API_DELTA)
    require(bundle.is_file() and not bundle.is_symlink() and bundle.stat().st_size<=MAX_BUNDLE_BYTES,"invalid package archive")
    require(sha256(bundle)==BUNDLE_SHA,"source bundle digest mismatch")
    with ZipFile(bundle) as outer:
        infos=outer.infolist()
        require(len(infos)==3 and {i.filename for i in infos}==OUTER_ENTRIES,"unexpected outer bundle members")
        for info in infos:
            regular(info);require(info.file_size<=MAX_BUNDLE_BYTES,"oversized outer member")
        require(outer.read("friday-source-revision.txt")==SOURCE.encode()+b"\n","source revision receipt mismatch")
        inner=outer.read("friday-runtime-source.zip")
        require(hashlib.sha256(inner).hexdigest()==INNER_SHA,"inner source ZIP digest mismatch")
        raw=outer.read("friday-runtime-manifest.json")
        require(hashlib.sha256(raw).hexdigest()==SOURCE_MANIFEST_SHA,"source manifest digest mismatch")
        manifest=json.loads(raw)
        require(manifest.get("ui_provenance")==UI_PROOF,"UI source pairing mismatch")
    require(manifest.get("source_revision")==SOURCE and str(manifest.get("root","")).rstrip("/")==ROOT and manifest.get("archive_sha256")==INNER_SHA,"wrong source manifest provenance")
    entries=manifest.get("files")
    require(isinstance(entries,list) and len(entries)==SOURCE_COUNT,"wrong source file count")
    expected={}
    for f in entries:
        require(isinstance(f,dict),"invalid manifest row")
        name=f.get("path")
        require(isinstance(name,str) and name.startswith(ROOT+"/"),"manifest outside source package")
        rel=safe_path(name[len(ROOT)+1:])
        require(rel not in expected,"duplicate manifest entry")
        require(f.get("git_mode") in {"100644","100755"} and re.fullmatch("[0-9a-f]{40}",str(f.get("git_blob_sha1",""))) and re.fullmatch("[0-9a-f]{64}",str(f.get("sha256",""))) and type(f.get("bytes")) is int and 0<=f["bytes"]<=MAX_PACKAGE_BYTES,"invalid source file metadata")
        expected[rel]=f
    actual={};total=0;seen=set()
    with ZipFile(io.BytesIO(inner)) as source:
        infos=source.infolist()
        require(len([i for i in infos if not i.is_dir()])==SOURCE_COUNT,"wrong inner file count")
        allowed_dirs=set()
        for rel in expected:
            parts=(ROOT+"/"+rel).split("/")
            allowed_dirs.update("/".join(parts[:i]) for i in range(1,len(parts)))
        dirs_seen=set()
        for info in infos:
            if info.is_dir():
                path=safe_path(info.filename.rstrip("/"))
                require(path in allowed_dirs and path not in dirs_seen and stat.S_IFMT(info.external_attr>>16) in {0,stat.S_IFDIR} and not info.flag_bits&1 and info.file_size==0,"unexpected or unsafe source directory")
                dirs_seen.add(path)
                continue
            regular(info)
            require(info.filename.startswith(ROOT+"/"),"source archive outside package")
            rel=safe_path(info.filename[len(ROOT)+1:])
            require(rel.casefold() not in seen,"duplicate/case-conflicting package path")
            seen.add(rel.casefold())
            require(rel in expected,"unexpected source member")
            total+=info.file_size
            require(total<=MAX_PACKAGE_BYTES and info.file_size==expected[rel]["bytes"],"bad source member length")
            data=source.read(info)
            sha=hashlib.sha256(data).hexdigest();blob=blob_hash(data)
            f=expected[rel]
            require(sha==f["sha256"] and blob==f["git_blob_sha1"],"source file hash mismatch: "+rel)
            actual[rel]={"git_mode":f["git_mode"],"git_blob_sha1":blob,"sha256":sha,"bytes":len(data)}
    require(set(actual)==set(expected),"source package membership mismatch")
    computed=tree_hash((p,f["git_mode"],f["git_blob_sha1"]) for p,f in actual.items())
    require(computed==TREE_SHA,"independent Git package tree hash mismatch")
    return actual,hashlib.sha256(raw).hexdigest()

def verify_old_and_runtime_delta(source,old_plan,baseline):
    require(old_plan.is_file() and sha256(old_plan)==OLD_PLAN_SHA,"old API release receipt mismatch")
    old=json.loads(old_plan.read_text())
    require(old.get("source_revision")==ui.API_REV and old.get("source_git_tree_sha1")==OLD_TREE and old.get("source_manifest_sha256")==OLD_MANIFEST,"old exact API source proof mismatch")
    old_files=old.get("source_files")or{}
    require(len(old_files)==577,"old source membership mismatch")
    delta={p for p in set(old_files)|set(source) if old_files.get(p)!=source.get(p)}
    require(delta==RUNTIME_DELTA,"unexpected V3 runtime file delta")
    require("api/chat_history_lookup.py" not in old_files and "api/chat_history_lookup.py" in source,"new helper preimage mismatch")
    require(source["api/server.py"]["sha256"]==SERVER_SHA,"independent server.py target hash mismatch")
    require(baseline.get("api_old_manifest_sha256")==OLD_MANIFEST and baseline.get("api_specialist_sha256")==OLD_SPECIALIST_SHA and baseline.get("api_history_helper_absent") is True and baseline.get("api_drop_in_exact")==ui.API_DROP and baseline.get("ui_drop_in_absent") is True,"live active API delta preimage mismatch")
    return delta

def plan(bundle,bundle_meta,run,comparisons,old_plan,ui_plan,baseline):
    source,manifest=package_files(bundle,bundle_meta,run,comparisons)
    delta=verify_old_and_runtime_delta(source,old_plan,baseline)
    path="/opt/friday-releases/"+SOURCE+"/friday-src"
    new_api="[Service]\nEnvironment=PYTHONDONTWRITEBYTECODE=1\nBindReadOnlyPaths="+path+":/opt/friday_universe/FRIDAY/src/friday\n"
    return {"mode":"offline-no-apply","revision":SOURCE,"ci":PACKAGE_CI,"run":PACKAGE_RUN,"source_tree":TREE_SHA,"source_manifest_sha256":manifest,"source_files":source,"runtime_delta":sorted(delta),"ui_provenance":UI_PROOF,"ui_files":ui_plan["files"],"new_ui_html_sha256":ui_plan["new_html_sha256"],"old_baseline":baseline,"new_api_drop_in":new_api,"old_api_drop_in":ui.API_DROP,"new_ui_drop_in":ui_plan["new_ui_drop_in_exact"],"rollback":"restore old API drop-in, remove only exact new UI drop-in, daemon-reload/restart only FRIDAY.service; verify prior source, old UI and health","activation":"blocked until separately approved, exact fresh preimages, root-owned immutable stage, isolated startup parity and one approved FRIDAY.service restart"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("bundle","bundle-meta","run","comparisons","old-plan","ui-export","ui-provenance","ui-export-meta","ui-provenance-meta","ui-run","ui-compares","baseline"):p.add_argument("--"+label,type=Path,required=True)
    a=p.parse_args();read=lambda x:json.loads(x.read_text())
    try:
        baseline=read(a.baseline)
        u=ui.verify(a.ui_export,a.ui_provenance,read(a.ui_export_meta),read(a.ui_provenance_meta),read(a.ui_run),read(a.ui_compares),baseline)
        result=plan(a.bundle,read(a.bundle_meta),read(a.run),read(a.comparisons),a.old_plan,u,baseline)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError) as e:
        print("V3 RELEASE REFUSED: "+str(e),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True,indent=2));return 0
if __name__=="__main__":sys.exit(main())
