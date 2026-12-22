#!/usr/bin/env python3
"""Pinned health successor offline release gate. No Git fetch or apply."""
import argparse
import hashlib
import io
import json
import re
import stat
import sys
from pathlib import Path
from zipfile import ZipFile

import v2_release as v2
from canonical_snapshot import validate as validate_canonical
from preflight import validate as validate_ui, sha256, require, safe_path

SOURCE = "390611a2615a3c9829941a9efdcbcb37592a2d3b"
PACKAGE_CI = "e9ac5f65e56cc999871002d1f5f64f2a02611264"
HEALTH_CI = "9257578463dca1fe8922ebe655f6937702579dd7"
PACKAGE_RUN = 51119943656
HEALTH_RUN = 51119271334
BUNDLE_ID = 17573088328
BUNDLE_SHA = "2306a86dc96c663aff2d64547db7726537b2a97938f6322152eee58572038c80"
INNER_SHA = "969ff002a4e829a96332ae8110ebda66389ba4db19337e6f215b2ee11923bdb9"
TREE_SHA = "be4453c1edc9e22dc9cd3618ddb654a2ae7df16b"
SOURCE_COUNT = 577
ROOT = "FRIDAY/src/friday"
WORKFLOW = ".github/workflows/voice-startup-regressions.yml"
OUTER_ENTRIES = {"friday-runtime-source.zip","friday-runtime-manifest.json","friday-source-revision.txt"}
MAX_BUNDLE_BYTES = 30*1024*1024
MAX_PACKAGE_BYTES = 100*1024*1024

def blob_hash(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def tree_hash(files):
    """Reconstruct Git tree Merkle SHA from paths, modes and blob IDs."""
    root={}
    for path,mode,blob in files:
        parts=path.split("/")
        require(parts and all(p and p not in {".",".."} for p in parts),"invalid Git tree path")
        cursor=root
        for part in parts[:-1]:
            require(part not in cursor or isinstance(cursor[part],dict),"tree file/directory conflict")
            cursor=cursor.setdefault(part,{})
        require(parts[-1] not in cursor,"duplicate Git tree entry")
        cursor[parts[-1]]=(mode,blob)
    def digest(node):
        data=b""
        for name,value in sorted(node.items(),key=lambda item:(item[0]+("/" if isinstance(item[1],dict) else "")).encode("utf-8")):
            mode,sha=("40000",digest(value)) if isinstance(value,dict) else value
            data+=mode.encode()+b" "+name.encode("utf-8")+b"\0"+bytes.fromhex(sha)
        return hashlib.sha1(b"tree "+str(len(data)).encode()+b"\0"+data).hexdigest()
    return digest(root)

def regular(info):
    require(stat.S_IFMT(info.external_attr>>16) in {0,stat.S_IFREG},"nonregular bundle member")
    require(not info.is_dir() and not info.flag_bits&1,"invalid bundle member")

def check_run(run,id,head):
    require(run.get("id")==id and run.get("head_sha")==head,"wrong proof run identity")
    require(run.get("status")=="completed" and run.get("conclusion")=="success" and run.get("event")=="workflow_dispatch","proof run not green")
    require(run.get("path")==WORKFLOW and (run.get("repository")or{}).get("full_name")=="surendra2304/FRIDAY-Universe","wrong proof workflow")

def check_compare(c,base,head,paths):
    require(c.get("base")==base and c.get("head")==head and c.get("status")=="ahead" and c.get("behind_by")==0 and not c.get("too_large"),"wrong or incomplete revision comparison")
    require(sorted(f["filename"] for f in c.get("files",[]))==sorted(paths),"unexpected revision delta")

def package_files(bundle,meta,package_run,health_run,comparisons):
    require(meta.get("id")==BUNDLE_ID and meta.get("name")=="friday-runtime-source-"+SOURCE,"wrong source bundle identity")
    require(meta.get("expired") is False and meta.get("digest")=="sha256:"+BUNDLE_SHA,"bundle metadata mismatch")
    link=meta.get("workflow_run")or{}
    require(link.get("id")==PACKAGE_RUN and link.get("head_sha")==PACKAGE_CI,"wrong source artifact run")
    check_run(package_run,PACKAGE_RUN,PACKAGE_CI)
    check_run(health_run,HEALTH_RUN,HEALTH_CI)
    require(len(comparisons)==3,"missing comparisons")
    check_compare(comparisons[0],v2.SOURCE_REV,SOURCE,["FRIDAY/.env.example","FRIDAY/src/friday/api/server.py","FRIDAY/tests/test_obs003_health_honesty.py"])
    check_compare(comparisons[1],SOURCE,PACKAGE_CI,[WORKFLOW])
    check_compare(comparisons[2],SOURCE,HEALTH_CI,[WORKFLOW])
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
        manifest=json.loads(raw)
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

def plan(export_zip,export_meta,ui_run,provenance_zip,provenance_meta,snapshot,expected,bundle,bundle_meta,package_run,health_run,comparisons):
    ui=validate_ui(v2.CI_REV,v2.EXPORT_ID,v2.RUN,v2.EXPORT_SHA256,export_zip,export_meta,ui_run)
    v2.provenance_files(provenance_zip,provenance_meta,ui["files"])
    require(expected==v2.EXPECTED_CANONICAL,"canonical expected manifest altered")
    canonical=validate_canonical(snapshot,expected)
    source,manifest_sha=package_files(bundle,bundle_meta,package_run,health_run,comparisons)
    release="/opt/friday-releases/"+SOURCE
    return {"mode":"dry-run-only","source_revision":SOURCE,"source_git_tree_sha1":TREE_SHA,
            "source_bundle_sha256":BUNDLE_SHA,"source_inner_sha256":INNER_SHA,"source_manifest_sha256":manifest_sha,
            "source_files":source,"ui_source_revision":v2.SOURCE_REV,"ui_ci_head":v2.CI_REV,"ui_files":ui["files"],
            "ui_run":v2.RUN,"package_run":PACKAGE_RUN,"health_run":HEALTH_RUN,"canonical":canonical,
            "release_path":release,
            "drop_in_path":"/etc/systemd/system/FRIDAY.service.d/99-reviewed-ui-export.conf",
            "api_and_ui_drop_in":f"[Service]\nEnvironment=PYTHONDONTWRITEBYTECODE=1\nBindReadOnlyPaths={release}/friday-src:/opt/friday_universe/FRIDAY/src/friday\nBindReadOnlyPaths={release}/ui-out:/opt/friday_universe/FRIDAY/ui/out\n",
            "blocked_without":["explicit approved scope","fresh canonical recapture","verified immutable staging","isolated startup parity","FRIDAY restart and rollback approval"]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("export-zip","export-meta","ui-run","provenance-zip","provenance-meta","snapshot","expected","bundle","bundle-meta","package-run","health-run","comparisons"):
        p.add_argument("--"+label,type=Path,required=True)
    a=p.parse_args()
    read=lambda p:json.loads(p.read_text())
    try:result=plan(a.export_zip,read(a.export_meta),read(a.ui_run),a.provenance_zip,read(a.provenance_meta),read(a.snapshot),read(a.expected),a.bundle,read(a.bundle_meta),read(a.package_run),read(a.health_run),read(a.comparisons))
    except (OSError,ValueError,TypeError,KeyError,RuntimeError) as exc:
        print("SUCCESSOR RELEASE REFUSED: "+str(exc),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True,indent=2));return 0

if __name__=="__main__":sys.exit(main())
