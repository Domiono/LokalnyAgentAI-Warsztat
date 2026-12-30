import tempfile,unittest
from pathlib import Path
from duplicates_fixture061 import FILES,EXCESS
from asset_duplicates061 import request,run
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestAssetDuplicates(unittest.TestCase):
 def test_policy(self):
  self.assertTrue(request("Znajdź duplikaty zasobów w projekcie"))
  self.assertTrue(request("Czy w projekcie są duplikaty zasobów?"))
  self.assertFalse(request("Usuń duplikaty zasobów w projekcie"))
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():
    p=d/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
   s=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close)
   r=s.chat.send("Znajdź duplikaty zasobów w projekcie")["answer"]
   self.assertIn(f"2 grup; dodatkowe bajty logiczne: {EXCESS} B.",r)
   self.assertIn("Metadane: 6 plików; porównano rzeczywiste bajty 5 plików",r)
   self.assertIn("textures/a.png",r);self.assertIn("textures/b.png",r);self.assertIn("models/x.obj",r)
   self.assertNotIn("textures/c.png",r);self.assertNotIn("secret",r);self.assertNotIn("notes.txt",r)
   self.assertEqual({k:(d/k).read_bytes() for k in FILES},FILES)
if __name__=="__main__":unittest.main()
