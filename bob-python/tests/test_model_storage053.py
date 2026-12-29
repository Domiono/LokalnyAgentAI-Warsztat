import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import gui,model_storage053 as s
from agent import Workspace,Memory
from model_profiles import PROFILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Storage(unittest.TestCase):
 def test_metadata_only(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);models=root/"models";models.mkdir();model=models/PROFILES["bielik15"].filename;model.write_bytes(b"synthetic")
   part=model.with_suffix(".part");part.write_bytes(b"part")
   (models/"unknown.gguf").write_bytes(b"not counted")
   with patch("shutil.disk_usage",return_value=type("D",(),{"free":5000000000})()):
    out=s.report(root);self.assertIn("13 B",out);self.assertIn("5.00 GB",out);self.assertIn("częściowe pobieranie",out);self.assertIn("rozmiar niezgodny",out);self.assertNotIn("unknown.gguf",out)
   m=Memory(":memory:");state=gui.State(Workspace(root),m,NoModel())
   with patch("chat_agent.__file__",str(root/"chat_agent.py")):
    out=state.action("chat_send",{"text":"Ile miejsca zajmują modele?"})["answer"]
    self.assertIn("13 B",out);self.assertIn("nie zużycie RAM-u",out)
   self.assertEqual(model.read_bytes(),b"synthetic");self.assertEqual(part.read_bytes(),b"part");m.db.close()
if __name__=="__main__":unittest.main()
