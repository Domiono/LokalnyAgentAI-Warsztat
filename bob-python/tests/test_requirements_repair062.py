import unittest,tempfile
from pathlib import Path
from agent import Workspace
from requirements_repair062 import candidate,prepare
from python_startup_fixture062 import FILES
class RequirementsRepair(unittest.TestCase):
 def test_proposal(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for p,b in FILES.items():(d/p).write_bytes(b)
   w=Workspace(d);self.assertEqual(prepare(w,"main.py"),["PyYAML"])
   self.assertEqual((d/"requirements.txt").read_bytes(),FILES["requirements.txt"])
   key=next(iter(w.pending));w.apply(key)
   self.assertEqual((d/"requirements.txt").read_bytes(),FILES["requirements.txt"]+b"PyYAML\n")
   with self.assertRaises(ValueError):prepare(w,"main.py")
 def test_scope_and_complex(self):
  self.assertEqual(candidate("requests==1\r\n",["yaml","unexpected"]),("requests==1\r\nPyYAML\r\n",["PyYAML"]))
  with self.assertRaises(ValueError):candidate("-r other.txt\n",["yaml"])
  with self.assertRaises(ValueError):candidate("",["unknown-name"])
