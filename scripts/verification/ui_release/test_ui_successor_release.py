import hashlib, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import ui_successor_release as u

def sha(b):return hashlib.sha256(b).hexdigest()

class Tests(unittest.TestCase):
    def fixture(self,p):
        files={"index.html":b'<script src="/friday/_next/static/a.js"></script>',"404.html":b"404","_next/static/a.js":b"let a=1;"}
        export=p/"export.zip"; provenance=p/"provenance.zip"
        with ZipFile(export,"w") as z:
            for name,data in files.items():z.writestr(name,data)
        m=json.dumps({"source_commit":u.SOURCE,"verified_ci_commit":u.CI,"files":[{"path":p,"bytes":len(b),"sha256":sha(b)} for p,b in files.items()]}).encode()
        with ZipFile(provenance,"w") as z:z.writestr("ui-export-provenance.json",m)
        overrides={"COUNT":len(files),"EXPORT_SHA":sha(export.read_bytes()),"PROVENANCE_SHA":sha(provenance.read_bytes()),"MANIFEST_SHA":sha(m)}
        meta=lambda n,name,h:{"id":n,"name":name,"expired":False,"digest":"sha256:"+h,"workflow_run":{"id":u.RUN,"head_sha":u.CI}}
        run={"id":u.RUN,"head_sha":u.CI,"path":u.WORKFLOW,"status":"completed","conclusion":"success","event":"workflow_dispatch","repository":{"full_name":"surendra2304/FRIDAY-Universe"}}
        compare=lambda base,head,paths:{"base":base,"head":head,"status":"ahead","behind_by":0,"files":[{"filename":x} for x in paths]}
        compares=[compare(u.SOURCE,u.CI,[u.WORKFLOW]),compare(u.API_REV,u.SOURCE,u.EXPECTED_UI_DELTA)]
        baseline={"api_source":u.ACTIVE_API,"api_server_sha256":u.API_SHA,"api_active":True,"health_http":200,"public_ui_sha256":u.OLD_UI,"ui_bind":False,"voice_active":True,"inference_active":True,"canonical_head":"6f2a652671ec43dab4876d1a0b17e0c0e702bb60","dirty_count":7}
        return [export,provenance,meta(u.EXPORT_ID,"friday-ui-static-export",overrides["EXPORT_SHA"]),meta(u.PROVENANCE_ID,"friday-ui-export-provenance",overrides["PROVENANCE_SHA"]),run,compares,baseline],overrides

    def test_exact_assets_and_api_mount_unchanged(self):
        with tempfile.TemporaryDirectory() as t:
            arguments,constants=self.fixture(Path(t))
            with patch.multiple(u,**constants):
                result=u.verify(*arguments)
                self.assertEqual(result["existing_api_drop_in_exact"],u.API_DROP)
                self.assertNotIn("/src/friday",result["new_ui_drop_in_exact"])
                self.assertEqual(len(result["files"]),3)

    def test_refuse_ui_drift_ci_and_api_preimage(self):
        with tempfile.TemporaryDirectory() as t:
            a,c=self.fixture(Path(t))
            with patch.multiple(u,**c):
                a[5][1]["files"].append({"filename":"FRIDAY/src/friday/api/server.py"})
                with self.assertRaises(ValueError):u.verify(*a)
                a[5][1]["files"].pop()
                a[6]["api_server_sha256"]="0"*64
                with self.assertRaises(ValueError):u.verify(*a)
                a[6]["api_server_sha256"]=u.API_SHA
                a[2]["digest"]="sha256:"+"0"*64
                with self.assertRaises(ValueError):u.verify(*a)

if __name__=="__main__":unittest.main()
