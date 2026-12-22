#!/usr/bin/env python3
"""V2 pinned, offline, no-write release plan. No service or stage action."""
import argparse
import hashlib
import json
import re
import stat
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

from canonical_snapshot import validate as validate_canonical
from preflight import validate as validate_ui, sha256, require, safe_path

SOURCE_REV = "d0c2bb4b952b00907188c180ed421877dfebe595"
CI_REV = "f30a93d792c2a95616150e896add021e130a546e"
RUN = 51116465965
EXPORT_ID = 17571826945
EXPORT_SHA256 = "9000e7c05284a623796a84bfb77f8a1c3ab66628e07a004e05f55a5768d6c32f"
PROVENANCE_ID = 17572675530
PROVENANCE_SHA256 = "c66e53112c157983fc7bbbdcef33519d500abfc3bf983acf3040d9e602710011"
MANIFEST_SHA256 = "9c2e4e074f255b5f2ec1189bb2fb1cad36bf8eb3d052c32ccc8d1d1f96d14fea"
EXPECTED_CANONICAL = json.loads("{\"checkout_head\":\"6f2a652671ec43dab4876d1a0b17e0c0e702bb60\",\"dirty_count\":7,\"source_blobs\":{\"FRIDAY/src/friday/agent/mixins/cognitive.py\":\"9beb24f95784b3feb5cfbb0e0c5c489153af6ba1\",\"FRIDAY/src/friday/agent/read_only_snapshots.py\":null,\"FRIDAY/src/friday/api/server.py\":\"cd86ad5ce0a3ad3c4b18da2b9d97c50d2c7076d0\",\"FRIDAY/src/friday/cognition/source_cards.py\":\"9b1aa2f1d45a0947ba55e57960c37c4db73ddfaf\",\"FRIDAY/src/friday/memory/memora_client.py\":\"a785b8d84a0b3af3671b1d8c2e84e88ae924629b\",\"FRIDAY/src/friday/proactive/daily_update.py\":\"bd276e8bb55ff2a82f76d4d05324832e1eafaea4\",\"FRIDAY/src/friday/agent/specialist_result_reads.py\":null,\"FRIDAY/src/friday/api/browser_vision.py\":null,\"FRIDAY/src/friday/api/chat_budget.py\":null,\"FRIDAY/src/friday/autonomous/owner_capabilities.py\":null,\"FRIDAY/src/friday/autonomous/repair_loop.py\":\"f6d5b7adb3a19b360f69e2bd69d28bef1c389955\"},\"html_sha256\":\"8c62445128a981d633fa302770d715adf24d7a892c5a79973f076ca3e191444d\"}")
PACKAGE = "FRIDAY/src/friday/"
SOURCE_DIGESTS = {
    "agent/mixins/cognitive.py": "9478550123d34c557d331362a11e9a333a20b61140ae826d6b12aca7357ec934",
    "agent/read_only_snapshots.py": "5cbc55a91feabd8fd87cd0c34f6075b82e1563f5b4e386c3a69e128d002e5a1c",
    "agent/specialist_result_reads.py": "f684476fb5b2bfda1e152639317b3d5fe7f268dcc8df742c80177d8f8dc5ec61",
    "api/browser_vision.py": "9b2fbd250d304e2258a32a54ddb35d8854cd431fec0ff9b7cb4ab440f461699d",
    "api/chat_budget.py": "b83d5e6ed71cc67bc24685d66997d6e81f769309a6def44411acbdd9e5ec8f60",
    "api/server.py": "c89aba53321d8eddc6472beb47eedbeb1c76e94f379adb4c0408ab786df5ef37",
    "autonomous/owner_capabilities.py": "81d145eb7e50da89b90e9164c148e7076ee13ade7191157120782c8831cea9e8",
    "autonomous/repair_loop.py": "457e5a881957f0b2fe0755cb7fdbe19f1837f4364622726ec9ac6783c259114a",
    "cognition/source_cards.py": "bb73bc0603b4cfe68e6de298f5857a97be1ece3e29998ea339e6a83fef7a6f83",
    "memory/memora_client.py": "4f5d89b6e5e25816983376da2aef5f718e2b3def1bbf402aa91724419e780613",
}

def provenance_files(archive, metadata, expected_manifest):
    require(metadata.get("id")==PROVENANCE_ID and metadata.get("name")=="friday-ui-provenance-"+CI_REV,"wrong provenance identity")
    require(metadata.get("expired") is False and metadata.get("digest")=="sha256:"+PROVENANCE_SHA256,"provenance metadata mismatch")
    link=metadata.get("workflow_run") or {}
    require(link.get("id")==RUN and link.get("head_sha")==CI_REV,"provenance run mismatch")
    require(archive.is_file() and not archive.is_symlink() and archive.stat().st_size<100000,"invalid provenance archive")
    require(sha256(archive)==PROVENANCE_SHA256,"provenance digest mismatch")
    with ZipFile(archive) as z:
        infos=z.infolist()
        require(len(infos)==2 and {i.filename for i in infos}=={"friday-source-revision.txt","friday-ui-files.sha256"},"unexpected provenance entries")
        for info in infos:
            require(stat.S_IFMT(info.external_attr>>16) in {0,stat.S_IFREG} and info.file_size<40000,"unsafe provenance entry")
        require(z.read("friday-source-revision.txt")==SOURCE_REV.encode()+b"\n","source revision proof mismatch")
        raw=z.read("friday-ui-files.sha256")
        require(hashlib.sha256(raw).hexdigest()==MANIFEST_SHA256,"manifest digest mismatch")
    files={}
    for line in raw.decode("utf-8").splitlines():
        match=re.fullmatch(r"([0-9a-f]{64})  \./(.+)",line)
        require(match,"invalid provenance file line")
        path=safe_path(match.group(2))
        require(path not in files,"duplicate provenance path")
        files[path]=match.group(1)
    require(len(files)==80 and files==expected_manifest,"provenance/export file mismatch")
    return files

def git_bytes(repo,*args):
    return subprocess.run(["git","--no-optional-locks","-C",str(repo),*args],check=True,capture_output=True,timeout=30).stdout

def validate_source_package(repo, package):
    require(package.is_dir() and not package.is_symlink(),"source package must be a regular directory")
    require(git_bytes(repo,"rev-parse",SOURCE_REV+"^{commit}").strip().decode()==SOURCE_REV,"source commit invalid")
    # CI head must differ from the reviewed source only by its CI workflow.
    require(git_bytes(repo,"diff","--name-only",SOURCE_REV,CI_REV).decode().splitlines()==[".github/workflows/voice-startup-regressions.yml"],"runtime source differs from CI artifact head")
    expected={}
    for row in git_bytes(repo,"ls-tree","--full-tree","-r","-z",SOURCE_REV,"--",PACKAGE).split(b"\0"):
        if not row: continue
        meta,path=row.split(b"\t",1)
        mode,kind,blob=meta.decode().split()
        require(mode in {"100644","100755"} and kind=="blob","nonregular tracked package path")
        full=path.decode()
        require(full.startswith(PACKAGE),"unexpected tracked path")
        relative=safe_path(full[len(PACKAGE):])
        require(relative not in expected,"duplicate tracked package path")
        expected[relative]=blob
    require(expected and len(expected)<=1000,"unexpected package size")
    actual={}
    for path in package.rglob("*"):
        require(not path.is_symlink(),"symlink in source package")
        if path.is_dir():continue
        require(path.is_file(),"nonregular source package entry")
        relative=safe_path(path.relative_to(package).as_posix())
        require(relative in expected,"unexpected package file: "+relative)
        contents=path.read_bytes()
        blob=hashlib.sha1(b"blob "+str(len(contents)).encode()+b"\0"+contents).hexdigest()
        require(blob==expected[relative],"package Git blob mismatch: "+relative)
        actual[relative]=hashlib.sha256(contents).hexdigest()
    require(set(actual)==set(expected),"missing package file")
    for name,digest in SOURCE_DIGESTS.items():
        require(actual.get(name)==digest,"independent reviewed source SHA mismatch: "+name)
    return actual

def plan(export_zip, export_meta, run_meta, provenance_zip, provenance_meta, snapshot, expected, repo, package):
    ui=validate_ui(CI_REV,EXPORT_ID,RUN,EXPORT_SHA256,export_zip,export_meta,run_meta)
    provenance_files(provenance_zip,provenance_meta,ui["files"])
    require(expected==EXPECTED_CANONICAL,"expected canonical manifest differs from pinned V2 review")
    canonical=validate_canonical(snapshot,expected)
    source_manifest=validate_source_package(repo,package)
    path="/opt/friday-releases/"+SOURCE_REV
    return {"mode":"dry-run-only","source_revision":SOURCE_REV,"ci_head":CI_REV,
            "ci_run":RUN,"ui_export_sha256":EXPORT_SHA256,"provenance_sha256":PROVENANCE_SHA256,
            "manifest_sha256":MANIFEST_SHA256,"ui_files":ui["files"],"source_files":source_manifest,
            "canonical":canonical,"release_path":path,
            "drop_in_path":"/etc/systemd/system/FRIDAY.service.d/99-reviewed-ui-export.conf",
            "ui_only_drop_in":f"[Service]\nBindReadOnlyPaths={path}/ui-out:/opt/friday_universe/FRIDAY/ui/out\n",
            "api_and_ui_drop_in":f"[Service]\nEnvironment=PYTHONDONTWRITEBYTECODE=1\nBindReadOnlyPaths={path}/friday-src:/opt/friday_universe/FRIDAY/src/friday\nBindReadOnlyPaths={path}/ui-out:/opt/friday_universe/FRIDAY/ui/out\n",
            "blocked_without":["exact approval","compatible Python 3.10 runtime tests","reviewed staging manifest","preflight recapture","FRIDAY API restart and rollback approval"]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("export-zip","export-meta","run-meta","provenance-zip","provenance-meta","snapshot","expected","git-repo","source-package"):
        p.add_argument("--"+label,type=Path,required=True)
    a=p.parse_args()
    try:
        read=lambda path:json.loads(path.read_text())
        result=plan(a.export_zip,read(a.export_meta),read(a.run_meta),a.provenance_zip,read(a.provenance_meta),read(a.snapshot),read(a.expected),a.git_repo,a.source_package)
    except (OSError,ValueError,TypeError,KeyError,RuntimeError,subprocess.SubprocessError) as exc:
        print("V2 RELEASE REFUSED: "+str(exc),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True,indent=2))
    return 0

if __name__=="__main__":sys.exit(main())
