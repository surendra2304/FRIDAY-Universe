import hashlib, io, json, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import successor_release as s

def sha(data):return hashlib.sha256(data).hexdigest()

class Tests(unittest.TestCase):
    def archive(self,root,unsafe=False):
        content={"x.py":b"x=1\n","a/b.py":b"b=2\n","a.txt":b"plain"}
        entries=[]
        b=io.BytesIO()
        with ZipFile(b,"w") as z:
            z.writestr("FRIDAY/","");z.writestr("FRIDAY/src/","");z.writestr(s.ROOT+"/","");z.writestr(s.ROOT+"/a/","")
            for p,data in content.items():
                full=s.ROOT+"/"+p
                entries.append({"path":full,"git_mode":"100644","git_blob_sha1":s.blob_hash(data),"sha256":sha(data),"bytes":len(data)})
                z.writestr(full,data)
            if unsafe:z.writestr("FRIDAY/outside/","")
        inner=b.getvalue();manifest={"source_revision":s.SOURCE,"root":s.ROOT,"archive_sha256":sha(inner),"files":entries}
        outer=root/"outer.zip"
        with ZipFile(outer,"w") as z:
            z.writestr("friday-runtime-manifest.json",json.dumps(manifest))
            z.writestr("friday-runtime-source.zip",inner)
            z.writestr("friday-source-revision.txt",s.SOURCE+"\n")
        digest=sha(outer.read_bytes())
        meta={"id":s.BUNDLE_ID,"name":"friday-runtime-source-"+s.SOURCE,"expired":False,"digest":"sha256:"+digest,"workflow_run":{"id":s.PACKAGE_RUN,"head_sha":s.PACKAGE_CI}}
        run=lambda id,head:{"id":id,"head_sha":head,"status":"completed","conclusion":"success","event":"workflow_dispatch","path":s.WORKFLOW,"repository":{"full_name":"surendra2304/FRIDAY-Universe"}}
        compare=lambda base,head,paths:{"base":base,"head":head,"status":"ahead","behind_by":0,"files":[{"filename":p} for p in paths]}
        comparisons=[compare(s.v2.SOURCE_REV,s.SOURCE,["FRIDAY/.env.example","FRIDAY/src/friday/api/server.py","FRIDAY/tests/test_obs003_health_honesty.py"]),compare(s.SOURCE,s.PACKAGE_CI,[s.WORKFLOW]),compare(s.SOURCE,s.HEALTH_CI,[s.WORKFLOW])]
        constants={"BUNDLE_SHA":digest,"INNER_SHA":sha(inner),"SOURCE_COUNT":len(content),"TREE_SHA":s.tree_hash((p,"100644",s.blob_hash(data)) for p,data in content.items())}
        return [outer,meta,run(s.PACKAGE_RUN,s.PACKAGE_CI),run(s.HEALTH_RUN,s.HEALTH_CI),comparisons],constants,content

    def test_tree_against_real_git_and_good_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);a,c,files=self.archive(p)
            repo=p/"repo";repo.mkdir()
            def git(*args):return subprocess.run(["git","-C",str(repo),*args],check=True,capture_output=True,text=True).stdout.strip()
            git("init","-q");git("config","user.email","fixture@example.invalid");git("config","user.name","fixture")
            for name,data in files.items():
                dest=repo/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
            git("add",".");git("commit","-qm","fixture archive")
            self.assertEqual(c["TREE_SHA"],git("rev-parse","HEAD^{tree}"))
            with patch.multiple(s,**c):
                verified,_=s.package_files(*a)
                self.assertEqual(set(verified),set(files))

    def test_rejects_wrong_tree_and_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,c,_=self.archive(Path(tmp))
            with patch.multiple(s,**{**c,"TREE_SHA":"0"*40}):
                with self.assertRaises(ValueError):s.package_files(*a)
            with patch.multiple(s,**c):
                a[-1][0]["files"].append({"filename":"FRIDAY/ui/app/page.tsx"})
                with self.assertRaises(ValueError):s.package_files(*a)

    def test_rejects_unexpected_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,c,_=self.archive(Path(tmp),unsafe=True)
            with patch.multiple(s,**c):
                with self.assertRaises(ValueError):s.package_files(*a)

    def test_rejects_duplicate_blob_path(self):
        with self.assertRaises(ValueError):
            s.tree_hash([("a","100644","1"*40),("a","100644","1"*40)])

if __name__=="__main__":unittest.main()
