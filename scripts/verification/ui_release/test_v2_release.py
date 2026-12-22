import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import v2_release as v2
from canonical_snapshot import SOURCE_FILES, ADDED_FILES, PROPERTIES

def digest(data):return hashlib.sha256(data).hexdigest()

class V2Tests(unittest.TestCase):
    def fixture(self,root):
        repo=root/"repo";repo.mkdir()
        def git(*args):
            return subprocess.run(["git","-C",str(repo),*args],check=True,capture_output=True,text=True).stdout.strip()
        git("init","-q");git("config","user.email","fixture@example.invalid");git("config","user.name","Synthetic fixture")
        source=repo/"FRIDAY/src/friday/agent/mixins";source.mkdir(parents=True)
        (source/"cognitive.py").write_text("fixture = True\n")
        git("add",".");git("commit","-qm","source")
        source_rev=git("rev-parse","HEAD")
        workflow=repo/".github/workflows";workflow.mkdir(parents=True);(workflow/"voice-startup-regressions.yml").write_text("fixture: true\n")
        git("add",".");git("commit","-qm","only workflow")
        ci_rev=git("rev-parse","HEAD")
        package=repo/"FRIDAY/src/friday"
        files={"index.html":b'<script src="/friday/_next/static/0.js"></script>',"404.html":b"<html>404</html>"}
        files.update({f"_next/static/{i}.js":f"const x={i};".encode() for i in range(78)})
        export=root/"export.zip"
        with ZipFile(export,"w") as z:
            for name,data in files.items():z.writestr(name,data)
        manifest="".join(f"{digest(data)}  ./{name}\n" for name,data in sorted(files.items())).encode()
        provenance=root/"provenance.zip"
        with ZipFile(provenance,"w") as z:
            z.writestr("friday-ui-files.sha256",manifest)
            z.writestr("friday-source-revision.txt",source_rev+"\n")
        export_sha=digest(export.read_bytes());prov_sha=digest(provenance.read_bytes())
        link={"id":v2.RUN,"head_sha":ci_rev}
        export_meta={"id":v2.EXPORT_ID,"name":"friday-ui-export-"+ci_rev,"expired":False,"digest":"sha256:"+export_sha,"workflow_run":link}
        prov_meta={"id":v2.PROVENANCE_ID,"name":"friday-ui-provenance-"+ci_rev,"expired":False,"digest":"sha256:"+prov_sha,"workflow_run":link}
        run={"id":v2.RUN,"head_sha":ci_rev,"event":"workflow_dispatch","status":"completed","conclusion":"success","repository":{"full_name":"surendra2304/FRIDAY-Universe"},"path":".github/workflows/voice-startup-regressions.yml"}
        expected={"checkout_head":"a"*40,"dirty_count":7,"source_blobs":{p:None if p in ADDED_FILES else "b"*40 for p in SOURCE_FILES},"html_sha256":"c"*64}
        snapshot={**expected,"host":"friday-server","voice_active":"active","unit":{k:"" for k in PROPERTIES}}
        snapshot["unit"].update(ActiveState="active",WorkingDirectory="/opt/friday_universe/FRIDAY",MainPID="123")
        overrides=dict(EXPECTED_CANONICAL=expected,SOURCE_REV=source_rev,CI_REV=ci_rev,EXPORT_SHA256=export_sha,PROVENANCE_SHA256=prov_sha,MANIFEST_SHA256=digest(manifest),SOURCE_DIGESTS={"agent/mixins/cognitive.py":digest((source/"cognitive.py").read_bytes())})
        return [export,export_meta,run,provenance,prov_meta,snapshot,expected,repo,package],overrides

    def test_good_and_source_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            a,patches=self.fixture(Path(t))
            with patch.multiple(v2,**patches):
                result=v2.plan(*a)
                self.assertEqual(len(result["ui_files"]),80)
                self.assertEqual(result["source_revision"],patches["SOURCE_REV"])
                self.assertIn("friday-src:/opt/friday_universe/FRIDAY/src/friday",result["api_and_ui_drop_in"])
                (a[-1]/"agent/mixins/cognitive.py").write_text("changed")
                with self.assertRaises(ValueError):v2.plan(*a)

    def test_wrong_provenance_and_live_preimage(self):
        with tempfile.TemporaryDirectory() as t:
            a,patches=self.fixture(Path(t))
            with patch.multiple(v2,**patches):
                a[4]["digest"]="sha256:"+"d"*64
                with self.assertRaises(ValueError):v2.plan(*a)
                a[4]["digest"]="sha256:"+patches["PROVENANCE_SHA256"]
                a[5]["html_sha256"]="d"*64
                with self.assertRaises(ValueError):v2.plan(*a)

if __name__=="__main__":unittest.main()
