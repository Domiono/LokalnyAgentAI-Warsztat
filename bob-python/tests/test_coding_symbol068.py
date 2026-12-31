import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,coding_structure068 as struct
from coding_symbol_fixture068 import *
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
 def test_two_natural_goals_actual_review_and_runtime_before_after(self):
  for i,(files,goal,path,old,new) in enumerate(CASES):
   if i:
    for k in BOOK:(self.root/k).unlink()
    (self.root/"calendar_app").rmdir()
   self.put(files)
   script="from booking import reservation_price;print(reservation_price(3),reservation_price(7))" if i==0 else "from storage import save_record;print(save_record(' abc '),save_record('qz'))"
   before=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True)
   self.assertNotEqual(before.returncode,0);self.assertIn("ImportError: cannot import name",before.stderr)
   ans=self.send(goal);self.assertIn("moduł",ans);self.assertIn("Jedyna jawna definicja",ans)
   self.assertEqual((self.root/path).read_bytes(),files[path]);k=next(iter(self.state.w.pending))
   self.assertEqual(self.state.w.pending[k]["package_import066"]["kind"],"symbol068");self.state.action("apply",{"id":k})
   self.assertEqual((self.root/path).read_bytes(),files[path].replace(old,new))
   after=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True)
   self.assertEqual(after.returncode,0,after.stderr);self.assertEqual(after.stdout.strip(),"111 259" if i==0 else "ABC QZ")
   self.assertEqual({k:(self.root/k).read_bytes() for k in files if k!=path},{k:v for k,v in files.items() if k!=path})
 def test_readonly_and_ambiguous(self):
  self.put(BOOK);a=self.send("Rezerwacja nie działa, tylko sprawdź")
  self.assertIn("brak funkcji daily_price",a);self.assertFalse(self.state.w.pending)
  self.put({"calendar_app/duplicate.py":BOOK["calendar_app/current.py"]})
  a=self.send(CASES[0][1]);self.assertIn("Nie potwierdziłem jednego bezpiecznego przeniesienia",a);self.assertFalse(self.state.w.pending)
 def test_unrelated_not_claimed(self):
  self.put(BOOK);self.assertIsNone(struct.request(self.state.chat,"Włosy postaci drgają, popraw","diagnosis"))
  self.assertFalse(self.state.w.pending)
 def test_dynamic_exports_held(self):
  self.put({**BOOK,"calendar_app/legacy.py":b"def __getattr__(name):\n    return lambda x: x\n"})
  a=self.send(CASES[0][1]);self.assertNotIn("Jedyna jawna definicja",a);self.assertFalse(self.state.w.pending)
 def test_old_module_import_side_effect_held(self):
  self.put({**BOOK,"calendar_app/legacy.py":BOOK["calendar_app/legacy.py"]+b"print('loading')\n"})
  self.assertNotIn("Jedyna jawna definicja",self.send(CASES[0][1]));self.assertFalse(self.state.w.pending)
 def test_late_scope_change_prior_undo_restored(self):
  self.put(BOOK);self.put({"unrelated.py":b"a=1\n"})
  k=self.state.w.propose("unrelated.py","a=2\n")["proposal"];self.state.action("apply",{"id":k})
  previous=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  self.assertIn("Jedyna jawna definicja",self.send(CASES[0][1]));k=next(iter(self.state.w.pending))
  old_prepare=self.state.undo.prepare
  def race(*args,**kwargs):
   value=old_prepare(*args,**kwargs);self.put({"calendar_app/duplicate.py":BOOK["calendar_app/current.py"]});return value
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"pliki zastępcze"):self.state.action("apply",{"id":k})
  self.assertEqual((self.root/CASES[0][2]).read_bytes(),BOOK[CASES[0][2]])
  self.assertEqual(previous,self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone())
 def test_correct_symbol_not_replaced(self):
  self.put({**BOOK,"calendar_app/legacy.py":BOOK["calendar_app/current.py"]})
  a=self.send(CASES[0][1]);self.assertNotIn("Jedyna jawna definicja",a);self.assertFalse(self.state.w.pending)
