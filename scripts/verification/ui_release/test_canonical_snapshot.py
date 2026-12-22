import copy
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from canonical_snapshot import SOURCE_FILES, PROPERTIES, validate, digest_path, Blocked

class Tests(unittest.TestCase):
    def fixture(self):
        expected={"checkout_head":"a"*40,"dirty_count":7,
            "source_blobs":{p:None if p.endswith("/read_only_snapshots.py") else "c"*40 for p in SOURCE_FILES},
            "html_sha256":"b"*64}
        snapshot=copy.deepcopy(expected)
        snapshot.update(host="friday-server",voice_active="active",unit={k:"" for k in PROPERTIES})
        snapshot["unit"].update(ActiveState="active",WorkingDirectory="/opt/friday_universe/FRIDAY",MainPID="12345")
        return snapshot,expected

    def test_positive(self):
        s,e=self.fixture()
        self.assertEqual(validate(s,e)["canonical_preimages"],"verified")

    def test_mismatch_preimages(self):
        for field,value in [("checkout_head","d"*40),("dirty_count",8),("html_sha256","d"*64)]:
            s,e=self.fixture();s[field]=value
            with self.assertRaises(Blocked):validate(s,e)
        for path in SOURCE_FILES:
            s,e=self.fixture();s["source_blobs"][path]="f"*40
            with self.assertRaises(Blocked):validate(s,e)

    def test_scope_and_unit(self):
        s,e=self.fixture();s["source_blobs"]["FRIDAY/.env"]="f"*40
        with self.assertRaises(Blocked):validate(s,e)
        for p,v in [("BindReadOnlyPaths","/x:/y"),("MainPID","0"),("ActiveState","inactive"),("WorkingDirectory","/tmp")]:
            s,e=self.fixture();s["unit"][p]=v
            with self.assertRaises(Blocked):validate(s,e)

    def test_digest_regular_absent_symlink(self):
        with TemporaryDirectory() as t:
            root=Path(t);p="one.py"
            self.assertIsNone(digest_path(root,p,True))
            (root/p).write_bytes(b"abc")
            self.assertEqual(digest_path(root,p,True),hashlib.sha1(b"blob 3\0abc").hexdigest())
            self.assertEqual(digest_path(root,p,False),hashlib.sha256(b"abc").hexdigest())
            (root/"link").symlink_to(root/p)
            with self.assertRaises(Blocked):digest_path(root,"link",True)

if __name__=="__main__":unittest.main()
