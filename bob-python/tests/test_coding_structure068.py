import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,coding_structure068 as struct
from coding_structure_fixture068 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def put(self,files):
  for k,v in files.items():
   f=self.root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_two_natural_multifile_goals_actual_review_and_independent_runtime(self):
  for i,(files,goal,path,old,new) in enumerate(CASES):
   if i:
    for k in CART:(self.root/k).unlink()
    (self.root/"orders").rmdir() if not any((self.root/"orders").iterdir()) else None
   self.put(files)
   script="from checkout import cart_total;print(cart_total([2,4,8]))" if i==0 else "from login import login_user;print(login_user('guest'),login_user('other'))"
   before=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True)
   self.assertNotEqual(before.returncode,0);self.assertIn("ModuleNotFoundError",before.stderr)
   ans=self.send(goal);self.assertIn("Plan lokalny: powiązałem",ans);self.assertIn("Jedyny plik",ans)
   self.assertEqual((self.root/path).read_bytes(),files[path]);k=next(iter(self.state.w.pending))
   self.assertTrue(self.state.w.pending[k]["coding_structure068"]);self.state.action("apply",{"id":k})
   self.assertEqual((self.root/path).read_bytes(),files[path].replace(old,new))
   after=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True)
   self.assertEqual(after.returncode,0,after.stderr);self.assertEqual(after.stdout.strip(),"14" if i==0 else "True False")
 def test_read_only_and_ambiguity(self):
  self.put(CART);a=self.send("Koszyk nie działa, tylko sprawdź")
  self.assertIn("brak orders/pricng.py",a);self.assertFalse(self.state.w.pending)
  self.put({"orders/another.py":CART["orders/pricing.py"]})
  a=self.send(CASES[0][1]);self.assertIn("nie znalazłem jednej bezpiecznej",a);self.assertFalse(self.state.w.pending)
 def test_unrelated_fault_not_claimed(self):
  self.put(CART)
  self.assertIsNone(struct.request(self.state.chat,"Włosy postaci drgają, popraw","diagnosis"))
  self.assertFalse(self.state.w.pending)
 def test_stale_replacement_at_last_write(self):
  self.put(CART);self.assertIn("Jedyny plik",self.send(CASES[0][1]));k=next(iter(self.state.w.pending))
  old_prepare=self.state.undo.prepare
  def race(*args,**kwargs):
   value=old_prepare(*args,**kwargs);self.put({"orders/another.py":CART["orders/pricing.py"]});return value
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"pliki zastępcze"):self.state.action("apply",{"id":k})
  self.assertEqual((self.root/CASES[0][2]).read_bytes(),CART[CASES[0][2]])
  self.assertIsNone(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone())
 def test_no_missing_module_concrete_diagnosis_only(self):
  self.put({**CART,CASES[0][2]:CART[CASES[0][2]].replace(CASES[0][3],CASES[0][4])})
  a=self.send(CASES[0][1]);self.assertIn("Nie wykryłem brakującego modułu",a);self.assertIn("checkout.py:1 → orders/checkout_flow.py",a);self.assertFalse(self.state.w.pending)

 def test_dynamic_path_mutation_not_repaired(self):
  self.put({**CART,"checkout.py":CART["checkout.py"]+b"sys.path.append('elsewhere')\n"})
  self.assertIn("Nie ma jednej bezpiecznej zmiany",self.send(CASES[0][1]));self.assertFalse(self.state.w.pending)
