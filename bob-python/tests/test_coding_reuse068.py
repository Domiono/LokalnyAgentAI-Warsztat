import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui
from coding_reuse_fixture068 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def put(self,files):
  for k,v in files.items():(self.root/k).write_bytes(v)
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_two_natural_goals_actual_reuse_approval_and_independent_runtime(self):
  for i,(files,goal,path,helper,name,args) in enumerate(CASES):
   if i:
    for k in BOOK:(self.root/k).unlink()
   self.put(files)
   script="from receipt import receipt_total;print(receipt_total(4,17),receipt_total(6,23))" if i==0 else "from inventory import inventory_count;print(inventory_count(13,9),inventory_count(31,11))"
   before=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True,check=True)
   self.assertEqual(before.stdout.strip(),"21 29" if i==0 else "22 42")
   ans=self.send(goal);self.assertIn("Znalazłem istniejącą funkcję",ans);self.assertIn("po 4/4",ans)
   self.assertIn(helper,ans);self.assertIn("jawny import",ans)
   self.assertEqual((self.root/path).read_bytes(),files[path]);k=next(iter(self.state.w.pending))
   self.assertEqual(self.state.w.pending[k]["text"].encode(),expected(files,path,helper,name,args))
   self.state.action("apply",{"id":k})
   after=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True,check=True)
   self.assertEqual(after.stdout.strip(),"68 138" if i==0 else "4 20")
   self.assertEqual((self.root/path).read_bytes(),expected(files,path,helper,name,args))
   self.assertEqual({k:(self.root/k).read_bytes() for k in files if k!=path},{k:v for k,v in files.items() if k!=path})
   read=self.send(("Rezerwacja nie liczy ceny" if i==0 else "Dostępna ilość nie liczy się")+", tylko sprawdź")
   self.assertIn("4/4 zaliczone",read);self.assertFalse(self.state.w.pending)
 def test_ambiguity_and_readonly(self):
  self.put(BOOK)
  a=self.send("Cena rezerwacji jest nieprawidłowa, tylko sprawdź")
  self.assertIn("istniejącą funkcję booking_cost",a);self.assertFalse(self.state.w.pending)
  self.put({"another_booking.py":BOOK["booking_rules.py"].replace(b"booking_cost",b"reservation_rule")})
  a=self.send(CASES[0][1]);self.assertIn("Kilka istniejących funkcji",a);self.assertFalse(self.state.w.pending)
 def test_protected_caller_tests_hold(self):
  self.put(BOOK)
  self.put({"test_receipt.py":b"from receipt import receipt_total\n\ndef test_receipt():\n    assert receipt_total(2,2) == 4\n"})
  a=self.send(CASES[0][1]);self.assertIn("własne próby",a);self.assertFalse(self.state.w.pending)
 def test_late_helper_drift_preserves_target_and_prior_undo(self):
  self.put(BOOK);self.put({"unrelated.py":b"x=1\n"})
  k=self.state.w.propose("unrelated.py","x=2\n")["proposal"];self.state.action("apply",{"id":k})
  prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  self.assertIn("istniejącą funkcję",self.send(CASES[0][1]));k=next(iter(self.state.w.pending))
  old_prepare=self.state.undo.prepare
  def race(*args,**kwargs):
   value=old_prepare(*args,**kwargs);self.put({"booking_rules.py":BOOK["booking_rules.py"].replace(b"*",b"-")});return value
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"dowody lub testy"):self.state.action("apply",{"id":k})
  self.assertEqual((self.root/"booking.py").read_bytes(),BOOK["booking.py"])
  self.assertEqual(prior,self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone())
 def test_unrelated_equal_function_not_claimed(self):
  self.put({**BOOK,"booking_rules.py":BOOK["booking_rules.py"].replace(b"booking_cost",b"strange_number")})
  self.assertNotIn("istniejącą funkcję",self.send(CASES[0][1]))
  self.assertTrue(self.state.w.pending)
