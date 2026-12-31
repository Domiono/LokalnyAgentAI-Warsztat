import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,coding_workflow068 as m
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def put(self,name,body):
  p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body,encoding="utf8");return p
 def run_goal(self,goal,write=True):return m.run(self.state.chat,goal,write)
 def price_fixture(self):
  path=self.put("checkout.py","def total(price, discount):\n    return price + discount\n")
  self.put("checkout.cases.csv","price;discount;expected\n100;20;80\n50;5;45\n7;2;5\n10;0;10\n")
  self.put("display.py","def caption(x):\n    return x\n")
  return path
 def test_natural_price_goal(self):
  p=self.price_fixture();original=p.read_bytes()
  ans=self.run_goal("Po naliczeniu rabatu kwota koszyka rośnie zamiast maleć, ogarnij to")
  self.assertIn("przed 1/4, po 4/4",ans);self.assertEqual(p.read_bytes(),original);k=next(iter(self.state.w.pending))
  self.state.action("apply",{"id":k});self.assertIn("price - discount",p.read_text())
 def test_unseen_text_goal(self):
  p=self.put("checkout_gate.py",'def allow(name: str, enabled: bool) -> bool:\n    return enabled or name.startswith("vip")\n')
  self.put("checkout_gate.cases.csv","name;enabled;expected\ntekst:vipA;bool:true;bool:true\ntekst:normal;bool:true;bool:false\ntekst:vipB;bool:false;bool:false\ntekst:anon;bool:false;bool:false\n")
  self.put("irrelevant.py","def fee(x):\n    return x\n")
  ans=self.run_goal("Nieprawidłowo wpuszcza do checkout gate nieaktywnego klienta VIP")
  self.assertIn("przed 2/4, po 4/4",ans);self.assertIn("enabled and",next(iter(self.state.w.pending.values()))["text"]);self.assertIn("enabled or",p.read_text())
 def test_analysis_only_no_pending(self):
  self.price_fixture();self.assertIn("1/4 zaliczone",self.run_goal("Rabat naliczany źle",False));self.assertFalse(self.state.w.pending)
 def test_ambiguity_multiple_failing_files(self):
  self.price_fixture();self.put("cart.py","def total(price, discount):\n    return price + discount\n");self.put("cart.cases.csv","price;discount;expected\n100;20;80\n50;5;45\n7;2;5\n10;0;10\n")
  self.assertIn("Brak jednego",self.run_goal("Rabat koszyka naliczany błędnie"));self.assertFalse(self.state.w.pending)
 def test_conflicting_second_oracle(self):
  self.price_fixture();self.put("checkout.py.cases.csv","price;discount;expected\n100;20;120\n50;5;55\n7;2;9\n10;0;10\n")
  self.assertIn("Nie znalazłem jednej",self.run_goal("Rabat koszyka naliczany błędnie"));self.assertFalse(self.state.w.pending)
 def test_stale_new_test_file_held(self):
  self.price_fixture();self.run_goal("Rabat koszyka naliczany błędnie");k=next(iter(self.state.w.pending));self.put("checkout.py.cases.csv","price;discount;expected\n100;20;120\n50;5;55\n7;2;9\n10;0;10\n")
  with self.assertRaisesRegex(ValueError,"Projekt, dowody"):m.verify(self.state.chat,self.state.w.pending[k])
 def test_no_test_evidence_no_guess(self):
  self.put("drive.py","def speed(v):\n    return v+1\n")
  self.assertIn("Brak powiązanych",self.run_goal("Samochód nie hamuje po puszczeniu gazu"));self.assertFalse(self.state.w.pending)
 def test_untrusted_code_not_executed(self):
  self.put("price.py",'def total(x):\n    return open("sentinel","w")\n');self.put("price.cases.csv","x;expected\n1;2\n2;4\n3;6\n4;8\n")
  self.run_goal("Cena jest zła, popraw");self.assertFalse(self.state.w.pending);self.assertFalse((self.root/"sentinel").exists())
 def test_contract_goal_plan_and_review(self):
  p=self.price_fixture();original=p.read_bytes();goal="Rabat koszyka naliczany błędnie"
  plan=m.build_plan(self.state.chat,goal,True)
  self.assertEqual(plan["constraints"]["network"],"none")
  step,state=m.execute_step(self.state.chat,goal,plan,plan["steps"][0])
  self.assertEqual(step["status"],"verified");self.assertFalse(self.state.w.pending);self.assertEqual(p.read_bytes(),original)
  step,state=m.execute_step(self.state.chat,goal,plan,plan["steps"][1],state)
  self.assertEqual(step["status"],"awaiting_approval");self.assertTrue(self.state.w.pending);self.assertEqual(p.read_bytes(),original)
 def test_contract_source_changed_before_review(self):
  self.price_fixture();goal="Rabat koszyka naliczany błędnie";plan=m.build_plan(self.state.chat,goal,True)
  step,state=m.execute_step(self.state.chat,goal,plan,plan["steps"][0])
  self.put("checkout.cases.csv","price;discount;expected\n100;20;120\n50;5;55\n7;2;9\n10;0;10\n")
  step,_=m.execute_step(self.state.chat,goal,plan,plan["steps"][1],state)
  self.assertEqual(step["status"],"inconclusive");self.assertFalse(self.state.w.pending)
 def test_contract_tamper_no_action(self):
  self.price_fixture();goal="Rabat koszyka naliczany błędnie";plan=m.build_plan(self.state.chat,goal,True)
  plan["steps"][0]["args"]["candidate"]=False
  with self.assertRaises(ValueError):m.execute_step(self.state.chat,goal,plan,plan["steps"][0])
  self.assertFalse(self.state.w.pending)
 def test_actual_late_stale_undo_preserved(self):
  p=self.price_fixture();self.put("old.py","x=1\n");k=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":k});before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.run_goal("Rabat koszyka naliczany błędnie");k=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[]
  def mutate(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root));handle=real(*a,**kw);self.put("checkout.py.cases.csv","price;discount;expected\n100;20;120\n50;5;55\n7;2;9\n10;0;10\n");injected.append(True);return handle
  with patch("agent.tempfile.NamedTemporaryFile",side_effect=mutate):
   with self.assertRaisesRegex(ValueError,"Projekt, dowody"):self.state.action("apply",{"id":k})
  self.assertEqual(injected,[True]);self.assertIn("price + discount",p.read_text());self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
 def test_existing_python_assertions_discovered(self):
  p=self.put("checkout.py","def total(price, discount):\n    return price + discount\n")
  self.put("tests/test_checkout.py","from checkout import total as calc\n\ndef test_prices():\n    assert calc(100, 20) == 80\n    assert calc(50, 5) == 45\n    assert calc(7, 2) == 5\n    assert calc(10, 0) == 10\n")
  answer=self.run_goal("Po naliczeniu rabatu kwota koszyka rośnie zamiast maleć")
  self.assertIn("tests/test_checkout.py: 1/4 zaliczone",answer);self.assertIn("po 4/4",answer)
  k=next(iter(self.state.w.pending));self.state.action("apply",{"id":k});self.assertIn("price - discount",p.read_text())
 def test_existing_assertions_with_arbitrary_expression_held(self):
  self.put("checkout.py","def total(price, discount):\n    return price + discount\n")
  self.put("tests/test_checkout.py","from checkout import total\ndef test_prices():\n    assert total(100, 20) == 80\n    assert total(50, 5) == open('sentinel','w')\n")
  answer=self.run_goal("Rabat koszyka błędny");self.assertIn("Niepotwierdzone źródło prób",answer);self.assertFalse(self.state.w.pending);self.assertFalse((self.root/"sentinel").exists())
 def test_partial_rank_scope_held(self):
  self.price_fixture();self.put("large.py","#"+("x"*13000)+"\n")
  ans=self.run_goal("Rabat koszyka błędny");self.assertIn("Zakres powiązania źródeł jest ograniczony",ans);self.assertFalse(self.state.w.pending)
