import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,package_import_repair066 as m
from package_import_repair_fixture066 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():
   f=self.root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self):return self.state.action("chat_send",{"text":TASK})["answer"]
 def test_actual_natural_and_review(self):
  self.assertIn("Jedyny plik w tym pakiecie",self.send())
  p=next(iter(self.state.w.pending))
  self.assertIn("Zapisano src/shop/panel.py",self.state.action("apply",{"id":p})["answer"])
  self.assertEqual((self.root/"src/shop/panel.py").read_bytes(),EXPECTED)
 def test_ambiguous(self):
  (self.root/"src/shop/another.py").write_bytes(FILES["src/shop/current.py"])
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_stale_new_candidate(self):
  self.send();p=next(iter(self.state.w.pending));(self.root/"src/shop/another.py").write_bytes(FILES["src/shop/current.py"])
  with self.assertRaisesRegex(ValueError,"pliki zastępcze"):self.state.action("apply",{"id":p})
  self.assertEqual((self.root/"src/shop/panel.py").read_bytes(),FILES["src/shop/panel.py"])
 def test_absolute_src_layout(self):
  (self.root/"src/shop/panel.py").write_bytes(FILES["src/shop/panel.py"].replace(b".former",b"shop.former"))
  self.assertIn("shop.former → shop.current",self.send())
 def test_external_import_not_claimed(self):
  (self.root/"src/shop/panel.py").write_bytes(b"from unknown.external import checkout\n")
  ans=self.send();self.assertNotIn("Jedyny plik",ans);self.assertFalse(self.state.w.pending)
 def test_rebound_export_held(self):
  p=self.root/"src/shop/current.py";p.write_bytes(FILES["src/shop/current.py"]+b"from external import checkout\n")
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_package_path_mutation_held(self):
  p=self.root/"src/shop/__init__.py";p.write_text("__path__.append('somewhere')")
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_stage_validation_error_does_not_fall_through(self):
  from unittest.mock import patch
  with patch.object(self.state.w,"propose",side_effect=ValueError("validation")):
   self.assertIn(m.HOLD,self.send())
  self.assertFalse(self.state.w.pending)
