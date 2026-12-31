import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
import gui,review_checks068 as r
from agent import Workspace,Memory
from review_checks_fixture068 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def put(self,files):
  for k,v in files.items():(self.root/k).write_bytes(v)
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def propose(self):
  a=self.send(GOAL);self.assertIn("po 4/4",a)
  k=next(iter(self.state.w.pending));self.assertEqual(self.state.w.pending[k]["text"].encode(),CANDIDATE)
  return k
 def test_natural_review_real_caller_regression_held(self):
  self.put(FILES);k=self.propose()
  before=subprocess.run([sys.executable,"-B","-c","from invoice import invoice_total;print(invoice_total(100,20),invoice_total(50,5))"],cwd=self.root,capture_output=True,text=True,check=True)
  self.assertEqual(before.stdout.strip(),"82 47")
  a=self.send(REVIEW);self.assertIn("invoice.py:1 korzysta z rates.py",a);self.assertIn("utracone 3",a);self.assertIn("oczekiwano 82, obecnie 82, po zmianie 122",a)
  self.assertIn("Zapis zostanie wstrzymany",a);self.assertIn("review_checks068",self.state.w.pending[k])
  with self.assertRaisesRegex(ValueError,"potwierdzoną utratę"):self.state.action("apply",{"id":k})
  self.assertEqual({p:(self.root/p).read_bytes() for p in FILES},FILES)
  # Independently execute only our trusted synthetic candidate in a different temp copy.
  with tempfile.TemporaryDirectory() as td:
   for p,v in FILES.items():(Path(td)/p).write_bytes(CANDIDATE if p=="rates.py" else v)
   after=subprocess.run([sys.executable,"-B","-c","from invoice import invoice_total;print(invoice_total(100,20),invoice_total(50,5))"],cwd=td,capture_output=True,text=True,check=True)
   self.assertEqual(after.stdout.strip(),"122 57")
 def test_review_safe_crossfile_proposal_and_actual_runtime(self):
  self.put(SAFE)
  # Both target/caller fail before; existing single-target auto-repair holds when
  # two independent failures are visible. Generic reviewed draft is a user-supplied proposal fixture.
  k=self.state.w.propose("rates.py",CANDIDATE.decode())["proposal"]
  a=self.send(REVIEW);self.assertIn("przed 2/8, po 8/8",a);self.assertIn("utracone 0",a);self.assertIn("invoice.py",a)
  self.state.action("apply",{"id":k});self.assertEqual((self.root/"rates.py").read_bytes(),CANDIDATE)
  after=subprocess.run([sys.executable,"-B","-c","from invoice import invoice_total;print(invoice_total(7,2),invoice_total(11,3))"],cwd=self.root,capture_output=True,text=True,check=True)
  self.assertEqual(after.stdout.strip(),"11 16")
  self.assertEqual({p:(self.root/p).read_bytes() for p in SAFE if p!="rates.py"},{p:v for p,v in SAFE.items() if p!="rates.py"})
 def test_late_test_drift_preserves_previous_undo(self):
  self.put(SAFE);self.put({"unrelated.py":b"x=1\n"})
  k=self.state.w.propose("unrelated.py","x=2\n")["proposal"];self.state.action("apply",{"id":k})
  previous=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  k=self.state.w.propose("rates.py",CANDIDATE.decode())["proposal"];self.assertIn("po 8/8",self.send(REVIEW))
  old_prepare=self.state.undo.prepare
  def race(*args,**kwargs):
   value=old_prepare(*args,**kwargs);self.put({"test_invoice.py":FILES["test_invoice.py"]});return value
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"testy przeglądu"):self.state.action("apply",{"id":k})
  self.assertEqual((self.root/"rates.py").read_bytes(),FILES["rates.py"])
  self.assertEqual(previous,self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone())
 def test_unsupported_caller_not_false_pass(self):
  self.put({**SAFE,"test_invoice.py":b"from invoice import invoice_total\n\ndef test_invoice():\n    for i in range(5):\n        assert invoice_total(i, 2) == i+4\n"})
  k=self.state.w.propose("rates.py",CANDIDATE.decode())["proposal"]
  a=self.send(REVIEW);self.assertIn("niepotwierdzone",a);self.assertNotIn("po 8/8",a)
  self.assertEqual((self.root/"rates.py").read_bytes(),FILES["rates.py"])
 def test_old_review_route_covers_ordinary_cases(self):
  self.put(FILES);k=self.state.w.propose("rates.py",CANDIDATE.decode())["proposal"]
  a=self.send("Przetestuj całą poprawkę przed zapisem");self.assertIn("utracone 3",a);self.assertIn("test_invoice.py",a)
 def test_csv_caller_independent_regression(self):
  self.put({k:v for k,v in FILES.items() if k!="test_invoice.py"})
  self.put({"invoice.cases.csv":b"price;discount;expected\n100;20;82\n50;5;47\n7;2;7\n10;0;12\n"})
  k=self.state.w.propose("rates.py",CANDIDATE.decode())["proposal"]
  a=self.send(REVIEW);self.assertIn("invoice.cases.csv",a);self.assertIn("utracone 3",a);self.assertIn("oczekiwano 82, obecnie 82, po zmianie 122",a)
  with self.assertRaisesRegex(ValueError,"potwierdzoną utratę"):self.state.action("apply",{"id":k})
  self.assertEqual((self.root/"rates.py").read_bytes(),FILES["rates.py"])
