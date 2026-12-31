import os,sys,pathlib,tempfile,unittest,copy,json
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/"recovery069"/"exact-source"/"bob-python"))
sys.path.insert(0,str(here.parent/"autonomy"))
import gui
from agent import Workspace,Memory
import flow_chat_pilot as p,flow_app as f,goal_contract068 as c
from test_rebuilt070 import n,expr,cmp,select,goal,vals
# Synthetic natural request; independent host annotation, not model-produced.
TEXT="Chcę prosty program do sprawdzenia, czy wystarczy mi wody na imprezę. Podam liczbę osób, litry na osobę, dodatkowy zapas i pojemność. Pokaż ile potrzebuję, ile zostanie i czy wystarczy."
G=goal("Woda na spotkanie",[
 n("people","Osoby","1","1000",True),n("per","Litry na osobę","0.1","20"),n("extra","Zapas litry","0","500"),n("capacity","Dostępne litry","1","10000"),expr("needed","people * per + extra"),expr("free","capacity - needed"),cmp("enough","capacity","needed","gte"),select("status","enough","Wystarczy","Brak wody")],[("needed","Potrzeba litrów"),("free","Zapas litrów"),("status","Ocena")])
class NoModel:
 def complete(self,*arg):raise AssertionError("no local model")
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.project=self.root/"project";self.project.mkdir();(self.project/"keep.txt").write_bytes(b"untouched")
  self.db=self.root/"chat.sqlite";self.key=os.urandom(32);self.clock=[0.0];self.open()
 def open(self):
  self.mem=Memory(str(self.db));self.state=gui.State(Workspace(self.project),self.mem,NoModel());self.p=p.Pilot(self.state,self.key,enabled=True,clock=lambda:self.clock[0])
 def tearDown(self):
  self.assertEqual({q.name:q.read_bytes() for q in self.project.iterdir()},{"keep.txt":b"untouched"});self.mem.db.close();self.tmp.cleanup()
 def advisory(self):return self.p.advisory(TEXT,G,explicit_pilot_event=True)
 def select(self):
  r=self.advisory();return self.p.select(r["token"],copy.deepcopy(G),explicit_selection=True)
 def keep(self):
  r=self.select();return self.p.keep(r["token"],r["source_sha"],explicit_keep_event=True)
 def test_feature_off_and_legacy(self):
  off=p.Pilot(self.state,self.key)
  with self.assertRaises(p.Hold):off.advisory(TEXT,G,explicit_pilot_event=True)
  self.assertEqual(off.legacy("chat_history",{}),self.state.action("chat_history",{}))
  self.assertEqual(off.legacy("info",{}),self.state.action("info",{}))
  self.assertEqual(self.state.chat.history(),[])
  # Actual old calculator route remains unchanged with pilot enabled.
  r=self.p.legacy("chat_send",{"text":"Oblicz 2+3"})
  self.assertIn("5",r["answer"])
 def test_actual_chat_structure_and_preview(self):
  a=self.advisory();self.assertEqual(a["status"],"advisory_only");self.assertFalse(a["source_created"]);self.assertEqual(self.state.chat.history()[-1]["role"],"user")
  r=self.p.select(a["token"],copy.deepcopy(G),explicit_selection=True)
  self.assertEqual(r["status"],"awaiting_approval");self.assertEqual([x["status"] for x in r["steps"]],["verified","verified","awaiting_approval"])
  self.assertEqual(self.state.chat.history()[-1]["role"],"user")
  k=self.p.keep(r["token"],r["source_sha"],explicit_keep_event=True);self.assertEqual(k["status"],"source_ready");self.assertEqual(k["history"][-1]["role"],"assistant")
  with self.assertRaises(p.Hold):self.p.keep(r["token"],r["source_sha"],explicit_keep_event=True)
  grant=self.p.open_action(k["id"],"preview",explicit_event=True);raw,headers=self.p.consume_action(grant,"preview")
  self.assertEqual(raw,f.create(G,c.digest(G))[0]);self.assertIn("sandbox allow-scripts",headers["Content-Security-Policy"])
  grant=self.p.open_action(k["id"],"export_html",explicit_event=True);self.p.revoke(explicit_event=True)
  with self.assertRaises(ValueError):self.p.consume_action(grant,"export_html")
  self.assertEqual(self.state.chat.history()[-1]["role"],"assistant")
  self.assertEqual(vals(G,{"people":"20","per":"1.5","extra":"5","capacity":"40"}),["35","5","Wystarczy"])
  self.assertEqual(vals(G,{"people":"10","per":"2","extra":"3","capacity":"20"}),["23","-3","Brak wody"])
  out=here/"proof";(out/"meeting-water.html").write_bytes(raw);(out/"meeting-water-goal.json").write_text(c.canonical(G));(out/"meeting-water-receipt.json").write_text(c.canonical(r["receipt"]));(out/"meeting-water-results.json").write_text(c.canonical(r["steps"]))
 def test_wrong_selection_stale_and_cancel(self):
  r=self.advisory()
  with self.assertRaises(p.Hold):self.p.select(r["token"]+"x",G,explicit_selection=True)
  r=self.advisory();fake=copy.deepcopy(G);fake["nodes"][4]["expression"]="people * per"
  with self.assertRaises(p.Hold):self.p.select(r["token"],fake,explicit_selection=True)
  r=self.select();self.p.legacy("chat_send",{"text":"Oblicz 2+3"})
  with self.assertRaises(p.Hold):self.p.keep(r["token"],r["source_sha"],explicit_keep_event=True)
  r=self.advisory()
  with self.assertRaises(p.Hold):self.p.select(r["token"],G,explicit_selection=True,cancelled=lambda:True)
 def test_disable_after_grant(self):
  k=self.keep();g=self.p.open_action(k["id"],"export_html",explicit_event=True)
  self.p.enabled=False
  with self.assertRaises(p.Hold):self.p.consume_action(g,"export_html")
  self.p.enabled=True
  with self.assertRaises(ValueError):self.p.consume_action(g,"export_html")
 def test_reopen_persistent_history_no_reactivation(self):
  k=self.keep();before=self.state.chat.history();old=self.p.open_action(k["id"],"export_zip",explicit_event=True)
  self.mem.db.close();self.open()
  self.assertEqual(self.state.chat.history(),before)
  with self.assertRaises(ValueError):self.p.consume_action(old,"export_zip")
  with self.assertRaises(ValueError):self.p.open_action(k["id"],"preview",explicit_event=True)
  # Restart during a second review: no auto-activation, no new assistant artifact.
  r=self.select();before=self.state.chat.history();self.mem.db.close();self.open()
  self.assertEqual(self.state.chat.history(),before)
  with self.assertRaises(p.Hold):self.p.keep(r["token"],r["source_sha"],explicit_keep_event=True)
if __name__=="__main__":unittest.main(verbosity=2)
