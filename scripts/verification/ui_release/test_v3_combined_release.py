import json, hashlib, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import v3_combined_release as v

class Tests(unittest.TestCase):
    def fixture(self,root):
        old={f"fixture/{i}.py":{"sha256":"a"*64} for i in range(575)}
        old["api/server.py"]={"sha256":v.ui.API_SHA};old["agent/specialist_result_reads.py"]={"sha256":v.OLD_SPECIALIST_SHA}
        new={**old,"api/server.py":{"sha256":v.SERVER_SHA},"agent/specialist_result_reads.py":{"sha256":"b"*64},"api/chat_history_lookup.py":{"sha256":"c"*64}}
        path=root/"old-plan.json"
        path.write_text(json.dumps({"source_revision":v.ui.API_REV,"source_git_tree_sha1":v.OLD_TREE,"source_manifest_sha256":v.OLD_MANIFEST,"source_files":old}))
        baseline={"api_old_manifest_sha256":v.OLD_MANIFEST,"api_specialist_sha256":v.OLD_SPECIALIST_SHA,"api_history_helper_absent":True,"api_drop_in_exact":v.ui.API_DROP,"ui_drop_in_absent":True}
        return new,path,baseline,hashlib.sha256(path.read_bytes()).hexdigest()

    def test_exact_runtime_delta(self):
        with tempfile.TemporaryDirectory() as t:
            new,p,b,d=self.fixture(Path(t))
            with patch.object(v,"OLD_PLAN_SHA",d):
                self.assertEqual(v.verify_old_and_runtime_delta(new,p,b),v.RUNTIME_DELTA)

    def test_refuses_extra_runtime_change_and_active_source_drift(self):
        with tempfile.TemporaryDirectory() as t:
            new,p,b,d=self.fixture(Path(t))
            with patch.object(v,"OLD_PLAN_SHA",d):
                new["fixture/1.py"]={"sha256":"f"*64}
                with self.assertRaises(ValueError):v.verify_old_and_runtime_delta(new,p,b)
                new["fixture/1.py"]={"sha256":"a"*64}
                b["api_specialist_sha256"]="0"*64
                with self.assertRaises(ValueError):v.verify_old_and_runtime_delta(new,p,b)

if __name__=="__main__":unittest.main()
