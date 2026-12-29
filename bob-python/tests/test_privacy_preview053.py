import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui
class NoModel:
 def complete(self,*a):raise AssertionError
def fixture():
 return {"config.py":b"needle "+b'x'*170+b'ghp_SYNTHETICFAKE\nneedle '+b'y'*190+b'ghp_SYNTHETICFAKE\nneedle safe\n',
 "notes.txt":b"-----BEGIN PRIVATE KEY-----\nneedle FAKEPEMBODY\n-----END PRIVATE KEY-----\n"}
class Privacy(unittest.TestCase):
 def test_redact_before_truncate_and_skip_pem(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);files=fixture()
   for k,v in files.items():(root/k).write_bytes(v)
   w=Workspace(root);m=Memory(":memory:");s=gui.State(w,m,NoModel())
   for cmd in ("Pokaż plik config.py","Znajdź w projekcie needle"):
    r=s.action("chat_send",{"text":cmd})["answer"]
    self.assertIn("ukryto wiersz",r);self.assertIn("needle safe",r)
    for prohibited in ("ghp","SYNTHETICFAKE","FAKEPEMBODY","notes.txt"):self.assertNotIn(prohibited,r)
   search=w.search("needle");self.assertEqual(search["skipped"],1);self.assertEqual(len(search["matches"]),3)
   self.assertEqual({k:(root/k).read_bytes() for k in files},files);m.db.close()
if __name__=="__main__":unittest.main()
