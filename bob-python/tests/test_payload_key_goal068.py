import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,payload_key_goal068 as p
from payload_key_fixture068 import *
class PayloadTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def put(self,files):
  for n,b in files.items():(self.root/n).write_bytes(b)
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,files,skip=()):
  for n,b in files.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def test_two_unseen_natural_goals_actual_runtime_and_approval(self):
  for i,(files,goal,path,old,new) in enumerate(CASES):
   if i:
    for n in CASES[i-1][0]:(self.root/n).unlink()
   self.put(files)
   test_script="from test_checkout import test_checkout;test_checkout();print('4/4')" if i==0 else "from test_save_reader import test_save;test_save();print('3/3')"
   def run():return subprocess.run([sys.executable,"-B","-c",test_script],cwd=self.root,capture_output=True,text=True)
   before=run();self.assertNotEqual(before.returncode,0);self.assertIn("KeyError",before.stderr)
   a=self.send(goal);n=4 if i==0 else 3;self.assertIn(f"przed 0/{n}, po {n}/{n}",a);self.assertIn("producent i wartości wyniku pozostają bez zmian",a)
   k=next(iter(self.state.w.pending));self.assertEqual(self.state.w.pending[k]["coding_workflow068"]["kind"],"payload_key068");self.unchanged(files)
   self.assertIn("Zapisano",self.state.action("apply",{"id":k})["answer"])
   self.unchanged(files,[path]);self.assertEqual((self.root/path).read_bytes(),files[path].replace(old,new))
   after=run();self.assertEqual(after.returncode,0,after.stderr);self.assertEqual(after.stdout.strip(),f"{n}/{n}")
 def test_readonly_and_ambiguous_values(self):
  self.put(CART);a=self.send("Koszyk nie działa, tylko sprawdź");self.assertIn("po 4/4",a);self.assertFalse(self.state.w.pending);self.unchanged(CART)
  q=self.root/"cart_api.py";q.write_bytes(CART[q.name].replace(b'"unit": "PLN"',b'"totl": amount'))
  self.assertIn(p.HOLD,self.send(CASES[0][1]));self.assertFalse(self.state.w.pending);self.unchanged(CART,[q.name])
 def test_contradictory_independent_test(self):
  self.put(CART);q=self.root/"test_checkout.py";q.write_bytes(CART[q.name].replace(b"== 35",b"== 900"))
  self.assertIn(p.HOLD,self.send(CASES[0][1]));self.assertFalse(self.state.w.pending);self.unchanged(CART,[q.name])
 def test_no_invented_dynamic_or_unrelated(self):
  self.put(CART);self.assertIsNone(p.request(self.state.chat,"Włosy drgają, popraw","diagnosis"))
  (self.root/"cart_api.py").write_bytes(CART["cart_api.py"].replace(b'amount,',b'amount + 1,'))
  self.assertIsNone(p.request(self.state.chat,CASES[0][1],"diagnosis"));self.assertFalse(self.state.w.pending)
 def test_additional_csv_not_ignored(self):
  self.put(CART);(self.root/"checkout.cases.csv").write_bytes(b"value;expected\n1;10\n2;20\n3;30\n")
  self.assertIn(p.HOLD,self.send(CASES[0][1]));self.assertFalse(self.state.w.pending);self.unchanged(CART)
 def test_stale_producer_and_new_companion(self):
  self.put(CART);self.assertIn("po 4/4",self.send(CASES[0][1]));k=next(iter(self.state.w.pending))
  q=self.root/"cart_api.py";q.write_bytes(CART[q.name]+b"# changed\n")
  with self.assertRaisesRegex(ValueError,"dowody lub testy"):self.state.action("apply",{"id":k})
  self.unchanged(CART,[q.name]);q.write_bytes(CART[q.name])
  (self.root/"checkout.cases.csv").write_bytes(b"value;expected\n1;10\n2;20\n3;30\n")
  with self.assertRaisesRegex(ValueError,"dowody lub testy"):self.state.action("apply",{"id":k})
  self.unchanged(CART)
 def test_final_scope_recheck_preserves_prior_undo(self):
  self.put(CART);extra=self.root/"notes.txt";extra.write_text("before")
  key=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":key})
  prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  self.assertIn("po 4/4",self.send(CASES[0][1]));k=next(iter(self.state.w.pending))
  q=self.root/"cart_api.py";prepare=self.state.undo.prepare
  def race(*a,**kw):
   v=prepare(*a,**kw);q.write_bytes(CART[q.name]+b"# late drift\n");return v
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"dowody lub testy"):self.state.action("apply",{"id":k})
  self.unchanged(CART,[q.name]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
if __name__=="__main__":unittest.main()
