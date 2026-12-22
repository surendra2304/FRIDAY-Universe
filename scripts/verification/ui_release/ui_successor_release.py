#!/usr/bin/env python3
"""Exact UI successor artifact and active API baseline gate. No stage/apply."""
import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path
from zipfile import ZipFile

from preflight import AssetParser, require, safe_path, sha256

SOURCE="8d826a3c4323009c8c0c11769ae19ce13b8e43b1"
CI="72835f0193087af1f052b0d927ed2317c724d3d0"
RUN=51122034064
EXPORT_ID=17575230101
PROVENANCE_ID=17574505913
EXPORT_SHA="aaaf8c741d8ce88fe3c1ba0e44de215211bd36f81b767948876651e79fec0023"
PROVENANCE_SHA="bef9600c892b376ef2c54ddc36938d8778ca9c328bba8396296f22eee3cbe372"
MANIFEST_SHA="34eb0cb7bb84a4efd8b433617b4a4d8184357d7b62132b6a790e5a0ae449d0d3"
COUNT=80
API_REV="390611a2615a3c9829941a9efdcbcb37592a2d3b"
ACTIVE_API="/opt/friday-releases/"+API_REV+"/friday-src"
API_SHA="65e412498604ece571c5826e5b9108847c56c4b869a0237ced3b9a3b859f2542"
OLD_UI="8c62445128a981d633fa302770d715adf24d7a892c5a79973f076ca3e191444d"
API_DROP="[Service]\nEnvironment=PYTHONDONTWRITEBYTECODE=1\nBindReadOnlyPaths="+ACTIVE_API+":/opt/friday_universe/FRIDAY/src/friday\n"
WORKFLOW=".github/workflows/voice-startup-regressions.yml"
EXPECTED_UI_DELTA=["FRIDAY/ui/app/ultron.css","FRIDAY/ui/components/stage/Conversation.tsx","FRIDAY/ui/lib/owner_dashboard_visual_check.py"]

def verify_compare(c,base,head,paths):
    require(c.get("base")==base and c.get("head")==head and c.get("status")=="ahead" and c.get("behind_by")==0 and not c.get("too_large"),"revision comparison mismatch")
    require(sorted(f["filename"] for f in c.get("files",[]))==sorted(paths),"unexpected source changes")

def verify_meta(meta,identity,name,digest):
    require(meta.get("id")==identity and meta.get("name")==name and meta.get("expired") is False and meta.get("digest")=="sha256:"+digest,"artifact identity/digest/expiry mismatch")
    run=meta.get("workflow_run")or{}
    require(run.get("id")==RUN and run.get("head_sha")==CI,"artifact CI proof mismatch")

def regular(info):
    require(not info.is_dir() and stat.S_IFMT(info.external_attr>>16) in {0,stat.S_IFREG} and not info.flag_bits&1,"unsafe archive member")

def verify(export,provenance,export_meta,provenance_meta,run,comparisons,baseline):
    verify_meta(export_meta,EXPORT_ID,"friday-ui-static-export",EXPORT_SHA)
    verify_meta(provenance_meta,PROVENANCE_ID,"friday-ui-export-provenance",PROVENANCE_SHA)
    require(run.get("id")==RUN and run.get("head_sha")==CI and run.get("status")=="completed" and run.get("conclusion")=="success" and run.get("event")=="workflow_dispatch" and run.get("path")==WORKFLOW and (run.get("repository")or{}).get("full_name")=="surendra2304/FRIDAY-Universe","exact CI run not green")
    require(len(comparisons)==2,"missing revision comparisons")
    verify_compare(comparisons[0],SOURCE,CI,[WORKFLOW])
    verify_compare(comparisons[1],API_REV,SOURCE,EXPECTED_UI_DELTA)
    for path,expected in ((export,EXPORT_SHA),(provenance,PROVENANCE_SHA)):
        require(path.is_file() and not path.is_symlink() and path.stat().st_size<10*1024*1024,"unsafe archive")
        require(sha256(path)==expected,"archive digest mismatch")
    with ZipFile(provenance) as z:
        infos=z.infolist()
        require(len(infos)==1 and infos[0].filename=="ui-export-provenance.json" and infos[0].file_size<100000,"unexpected provenance entry")
        regular(infos[0]);raw=z.read(infos[0])
    require(hashlib.sha256(raw).hexdigest()==MANIFEST_SHA,"provenance manifest hash mismatch")
    m=json.loads(raw)
    require(m.get("source_commit")==SOURCE and m.get("verified_ci_commit")==CI,"wrong source or CI receipt")
    rows=m.get("files")
    require(isinstance(rows,list) and len(rows)==COUNT,"wrong provenance count")
    expected={}
    for row in rows:
        name=safe_path(row["path"])
        require(name not in expected and type(row.get("bytes")) is int and 0<=row["bytes"]<=30*1024*1024 and re.fullmatch("[0-9a-f]{64}",str(row.get("sha256",""))),"invalid provenance row")
        expected[name]={"bytes":row["bytes"],"sha256":row["sha256"]}
    actual={};seen=set();refs=set();total=0
    with ZipFile(export) as z:
        require(len(z.infolist())==COUNT,"wrong export file count")
        for info in z.infolist():
            regular(info);name=safe_path(info.filename)
            require(name.casefold() not in seen and name in expected,"duplicate or unexpected asset")
            seen.add(name.casefold());total+=info.file_size
            require(total<100*1024*1024 and info.file_size==expected[name]["bytes"],"asset length mismatch")
            data=z.read(info);digest=hashlib.sha256(data).hexdigest()
            require(digest==expected[name]["sha256"],"asset digest mismatch: "+name)
            actual[name]={"bytes":len(data),"sha256":digest}
            if name.endswith(".html"):
                p=AssetParser();p.feed(data.decode("utf-8"));refs.update(p.assets)
    require(actual==expected and "index.html" in actual and "404.html" in actual and refs and not refs-set(actual),"missing or mismatching static export assets")
    require(baseline.get("api_source")==ACTIVE_API and baseline.get("api_server_sha256")==API_SHA and baseline.get("api_active") is True and baseline.get("health_http")==200 and baseline.get("public_ui_sha256")==OLD_UI and baseline.get("ui_bind") is False,"active API or UI baseline drift")
    require(baseline.get("voice_active") is True and baseline.get("inference_active") is True and baseline.get("canonical_head")=="6f2a652671ec43dab4876d1a0b17e0c0e702bb60" and baseline.get("dirty_count")==7,"fleet or canonical baseline drift")
    release="/opt/friday-releases/"+SOURCE+"/ui-out"
    drop_text="[Service]\nBindReadOnlyPaths="+release+":/opt/friday_universe/FRIDAY/ui/out\n"
    return {"mode":"offline-no-apply","source":SOURCE,"ci":CI,"run":RUN,"manifest_sha256":MANIFEST_SHA,"files":actual,
            "new_html_sha256":actual["index.html"]["sha256"],"baseline":baseline,
            "existing_api_drop_in":"/etc/systemd/system/FRIDAY.service.d/99-reviewed-api-source.conf","existing_api_drop_in_exact":API_DROP,
            "new_ui_drop_in":"/etc/systemd/system/FRIDAY.service.d/99-reviewed-ui-export.conf","new_ui_drop_in_exact":drop_text,
            "release_path":release,
            "combined_release_gate":"next API source package independently verified + compare exact UI tree to this source + fresh canonical/source/asset/voice/inference checks + explicit API+UI single restart approval",
            "rollback":"Restore existing exact 390611 API drop-in, remove only the newly added exact UI drop-in, systemd daemon-reload then restart only FRIDAY.service; verify source hash, old HTML hash, HTTP health, voice/inference PIDs, canonical hashes."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("export","provenance","export-meta","provenance-meta","run","comparisons","baseline"):p.add_argument("--"+label,type=Path,required=True)
    a=p.parse_args();read=lambda x:json.loads(x.read_text())
    try:plan=verify(a.export,a.provenance,read(a.export_meta),read(a.provenance_meta),read(a.run),read(a.comparisons),read(a.baseline))
    except (OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("UI RELEASE REFUSED: "+str(e),file=sys.stderr);return 2
    print(json.dumps(plan,sort_keys=True,indent=2));return 0

if __name__=="__main__":sys.exit(main())
