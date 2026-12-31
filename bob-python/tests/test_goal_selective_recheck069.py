from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_flow068 as g,goal_contract068 as contract,goal_selective_recheck069 as s
from goal_selective_recheck_fixture069 import FILES,STEPS,MUTATIONS
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class Selective(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("network")):return self.state.action("chat_send",{"text":q})["answer"]
 def cp(self):return g.ChatStore(self.state.chat).load()
 def test_full_dialogue(self):
  expected=dict(FILES);saved=None;counts={1:1,4:1,8:1}
  for i,(q,frags) in enumerate(STEPS):
   for name,body in MUTATIONS.get(i,{}).items():(self.root/name).write_bytes(body);expected[name]=body
   with patch.object(g.legacy_plan,"step_report",wraps=g.legacy_plan.step_report) as spy:r=self.send(q)
   for fragment in frags:self.assertIn(fragment,r,(q,r))
   if i in (0,7):saved=self.cp();self.assertEqual(spy.call_count,2)
   else:self.assertEqual(self.cp(),saved);self.assertEqual(spy.call_count,counts.get(i,0))
   if i in counts:
    cmd=spy.call_args.args[1];self.assertEqual(cmd[1][0][1][0],{1:"Config.json",4:"Dane.csv",8:"Obraz.png"}[i])
    self.assertNotIn({1:"Dane.csv",4:"Config.json",8:"Dzwiek.wav"}[i],r)
  self.assertEqual({name:(self.root/name).read_bytes() for name in FILES},expected)
 def test_untouched_unselected_and_preflight(self):
  self.send(STEPS[0][0]);old=self.cp();(self.root/"Dane.csv").unlink()
  self.assertIn("1/1",self.send(STEPS[1][0]));self.assertEqual(self.cp(),old)
  with patch.object(g.legacy_plan,"step_report",side_effect=AssertionError("no prefix read")):
   self.assertIn(s.HOLD,self.send("Sprawdź ponownie tylko Config.json i Dane.csv"))
 def test_no_warnings_not_no_defects(self):
  self.send("Sprawdź Dane.csv i Obraz.png");old=self.cp()
  with patch.object(g.legacy_plan,"step_report",side_effect=AssertionError("not selected")):
   r=self.send("Sprawdź ponownie tylko pliki z ostrzeżeniami");self.assertEqual(r,s.NONE)
  self.assertEqual(self.cp(),old)
 def test_warning_steps_vs_whole_file(self):
  self.send("Podaj liczbę powtórzonych kluczy Config.json i jego SHA-256, a z Dane.csv liczbę kolumn.")
  with patch.object(g.legacy_plan,"step_report",wraps=g.legacy_plan.step_report) as spy:
   r=self.send("Powtórz tylko ostrzeżenia");self.assertIn("1/1",r);self.assertEqual(spy.call_count,1)
  with patch.object(g.legacy_plan,"step_report",wraps=g.legacy_plan.step_report) as spy:
   r=self.send("Powtórz tylko pliki z błędami");self.assertIn("2/2",r);self.assertEqual(spy.call_count,2)
 def test_partial_and_tamper(self):
  self.send(STEPS[0][0]);old=self.cp();(self.root/"Config.json").write_bytes(b'bad')
  r=self.send("Sprawdź ponownie tylko Dane.csv i Config.json")
  self.assertIn("1/2",r);self.assertIn("Pozostałe wybrane kroki niepotwierdzone: Config.json",r);self.assertEqual(self.cp(),old)
  a=self.state.chat.last_anchor();self.assertEqual(a["kind"],s.KEY)
  a["row"]["reports"][0]["result"]["message"]=a["row"]["reports"][0]["result"]["message"].replace("rekordy danych 2","rekordy danych 99")
  a["row"]["reports"][0]["sha"]=contract.digest(a["row"]["reports"][0]["result"])
  self.assertIsNone(s.evidence(self.state.chat,a))
 def test_cancel_keeps_only_real_verified_prefix(self):
  from contextlib import contextmanager
  self.send(STEPS[0][0]);old=self.cp();called=[];original=g.legacy_plan.step_report
  @contextmanager
  def window():
   yield lambda:bool(called)
  def once(*args):
   called.append(args[1][1][0][1][0]);return original(*args)
  with patch("research_stop059.local_goal_window068",window),patch.object(g.legacy_plan,"step_report",side_effect=once):
   r=self.send("Sprawdź ponownie tylko Dane.csv i Config.json")
  self.assertEqual(called,["Dane.csv"]);self.assertIn("1/2",r);self.assertEqual(self.cp(),old)
 def test_scope_changed_during_read_no_false_result(self):
  self.send(STEPS[0][0]);old=self.cp();original=g.legacy_plan.step_report
  def once(*args):
   result=original(*args)
   with self.state.chat.db:self.state.chat.db.execute("DELETE FROM chat_options WHERE name=?",(g.SCOPE_KEY,))
   return result
  with patch.object(g.legacy_plan,"step_report",side_effect=once) as spy:
   r=self.send("Sprawdź ponownie tylko Dane.csv i Config.json")
  self.assertEqual(spy.call_count,1);self.assertEqual(r,s.HOLD);self.assertEqual(self.cp(),old)
 def test_scope_and_mixed(self):
  for q in ("Sprawdź ponownie tylko Dane.csv i wyślij","Sprawdź ponownie tylko nowe.json","Powtórz tylko Dane.csv; usuń Config.json","Sprawdź ponownie tylko ../Config.json"):
   self.assertTrue(s.looks(q))
  self.send(STEPS[0][0]);old=self.cp()
  with patch.object(g.legacy_plan,"step_report",side_effect=AssertionError("must not read")):
   for q in ("Sprawdź ponownie tylko Dane.csv i wyślij","Sprawdź ponownie tylko nowe.json","Powtórz tylko Dane.csv; usuń Config.json","Sprawdź ponownie tylko ../Config.json"):
    self.assertIn(s.HOLD,self.send(q))
  self.assertEqual(self.cp(),old)
if __name__=="__main__":unittest.main()
