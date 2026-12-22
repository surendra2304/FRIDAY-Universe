import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile, ZipInfo
import stat
from preflight import validate, PreflightError

REV = "a" * 40
RUN = 123
ID = 456

class Tests(unittest.TestCase):
    def fixture(self, tmp, extra=None, **kwargs):
        path = Path(tmp) / "artifact.zip"
        files = {
            "index.html": '<script src="/friday/_next/static/a.js"></script>',
            "404.html": '<html>not found</html>',
            "_next/static/a.js": 'const a=1;',
        }
        if extra:
            files.update(extra)
        with ZipFile(path,"w") as z:
            for name, data in files.items():
                z.writestr(name,data)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        run = {"id": RUN, "head_sha": REV, "event":"workflow_dispatch",
               "status":"completed","conclusion":"success",
               "repository":{"full_name":"surendra2304/FRIDAY-Universe"},
               "path":".github/workflows/voice-startup-regressions.yml"}
        meta = {"id":ID,"name":"friday-ui-export-"+REV,"expired":False,
                "digest":"sha256:"+digest,"workflow_run":{"id":RUN,"head_sha":REV}}
        return [REV,ID,RUN,digest,path,meta,run]

    def test_good(self):
        with tempfile.TemporaryDirectory() as t:
            inputs=self.fixture(t)
            before=sorted(Path(t).iterdir())
            plan=validate(*inputs)
            self.assertEqual(before,sorted(Path(t).iterdir()))
            self.assertEqual(plan["mode"],"dry-run-only")
            self.assertEqual(plan["asset_count"],1)
            self.assertEqual(plan["canonical_path"],"/opt/friday_universe/FRIDAY/ui/out")
            self.assertIn("/opt/friday-releases/"+REV+"/ui-out:", plan["drop_in"])

    def test_digest_revision_and_run(self):
        with tempfile.TemporaryDirectory() as t:
            for index, replacement in [(0,"b"*40),(1,999),(2,999),(3,"b"*64)]:
                inputs=self.fixture(t);inputs[index]=replacement
                with self.assertRaises(PreflightError):validate(*inputs)
            inputs=self.fixture(t);inputs[6]["conclusion"]="failure"
            with self.assertRaises(PreflightError):validate(*inputs)
            inputs=self.fixture(t);inputs[5]["expired"]=True
            with self.assertRaises(PreflightError):validate(*inputs)

    def test_unsafe_paths_and_missing_assets(self):
        with tempfile.TemporaryDirectory() as t:
            for name in ["../oops","/absolute","_next/../secret","_next\\oops","_next/.env","_next/key.pem"]:
                with self.subTest(name=name):
                    with self.assertRaises(PreflightError):
                        validate(*self.fixture(t,{name:"bad"}))
            with self.assertRaises(PreflightError):
                validate(*self.fixture(t,{"index.html":'<script src="/friday/_next/static/absent.js"></script>'}))
            with self.assertRaises(PreflightError):
                validate(*self.fixture(t,{"INDEX.HTML":"duplicate"}))

    def test_nonregular_symlink_entry(self):
        with tempfile.TemporaryDirectory() as t:
            inputs=self.fixture(t)
            info=ZipInfo("_next/unsafe")
            info.create_system=3
            info.external_attr=(stat.S_IFLNK|0o777)<<16
            with ZipFile(inputs[4],"a") as z:z.writestr(info,"/etc/passwd")
            digest=hashlib.sha256(inputs[4].read_bytes()).hexdigest()
            inputs[3]=digest;inputs[5]["digest"]="sha256:"+digest
            with self.assertRaises(PreflightError):validate(*inputs)

if __name__ == "__main__":unittest.main()
