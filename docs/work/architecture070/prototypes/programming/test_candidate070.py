import os,sys,pathlib,tempfile,unittest,copy,json,subprocess
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/"recovery069"/"exact-source"/"bob-python"))
sys.path.insert(0,str(here.parent/"autonomy"))
import gui
from agent import Workspace,Memory
import candidate_adapter as a,artifact_bridge as b,flow_app as f,goal_contract068 as c,controller070 as ctl
from test_rebuilt070 import n,expr,cmp,select,goal,vals
# Natural request is independently annotated by host. No NLP model was run.
TEXT="Zrób mi program offline do planowania transportu sadzonek. Wpisuję liczbę tac, sadzonki na tacę, liczbę dodatkowych sadzonek oraz wielkość auta. Pokaż łączną liczbę sadzonek z zapasem, ile miejsca zostanie i czy się zmieszczą."
G=goal("Transport sadzonek",[
 n("trays","Liczba tac","1","100",True),n("plants","Sadzonki na tacę","1","100",True),n("reserve","Dodatkowe sadzonki","0","500",True),n("capacity","Pojemność","1","100000",True),expr("base","trays * plants"),expr("needed","base + reserve"),expr("free","capacity - needed"),cmp("fits","capacity","needed","gte"),select("status","fits","Mieszczą się","Brak miejsca")],[("needed","Potrzeba miejsc"),("free","Zapas miejsc"),("status","Ocena")])
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class T(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.t.name);(self.root/"keep.txt").write_bytes(b"untouched")
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel());self.chat=self.state.chat;self.host=b.Host(os.urandom(32));self.s=a.Candidate(self.chat,self.host);self.chat.add("user",TEXT)
 def tearDown(self):
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},{"keep.txt":b"untouched"});self.mem.db.close();self.t.cleanup()
 def prepare(self):return self.s.prepare(TEXT,G,copy.deepcopy(G),explicit_host_approval=True)
 def test_typed_manual_candidate(self):
  approval,plan,reg=self.prepare()
  self.assertEqual([x["effect"] for x in plan["contract"]["steps"]],["local_candidate","local_read","review_proposal"])
  self.assertFalse(ctl.valid_plan(plan,reg,plan))
  # Even a hypothetical direct registered dispatch is held.
  with self.assertRaises(ValueError):reg["create_flow_candidate070"].call(plan["contract"]["steps"][0],{})
  x=self.s.stage(approval,plan);y=self.s.verify(approval,plan,x);raw,r,z=self.s.review(approval,plan,y)
  self.assertEqual([x["status"],y["status"],z["status"]],["verified","verified","awaiting_approval"])
  self.assertEqual(raw,f.create(G,c.digest(G))[0]);self.assertFalse(z["evidence"]["saved"]);self.assertFalse(z["evidence"]["executed"])
  self.assertEqual(self.chat.history()[-1]["role"],"user") # no chat artifact persisted
  with self.assertRaises(ValueError):self.s.review(approval,plan,y)
  out=here/"proof";(out/"seedlings.html").write_bytes(raw);(out/"seedlings-receipt.json").write_text(c.canonical(r));(out/"seedlings-goal.json").write_text(c.canonical(G));(out/"seedlings-plan.json").write_text(c.canonical(plan));(out/"seedlings-step-results.json").write_text(c.canonical([x,y,z]))
  # Actual synthetic source runtime; not Bob executing user program.
  self.assertEqual(vals(G,{"trays":"10","plants":"12","reserve":"12","capacity":"140"}),["132","8","Mieszczą się"])
  self.assertEqual(vals(G,{"trays":"3","plants":"20","reserve":"15","capacity":"70"}),["75","-5","Brak miejsca"])
 def test_unapproved_and_cancel(self):
  with self.assertRaises(ValueError):self.s.prepare(TEXT,G,G)
  fake=copy.deepcopy(G);fake["nodes"][5]["expression"]="base * 2"
  with self.assertRaises(ValueError):self.s.prepare(TEXT,G,fake,explicit_host_approval=True)
  a,p,_=self.prepare()
  with self.assertRaises(ValueError):self.s.stage(a,p,lambda:True)
  self.assertIsNone(self.s.raw)
  a,p,_=self.prepare();x=self.s.stage(a,p);self.s.cancel()
  with self.assertRaises(ValueError):self.s.verify(a,p,x)
  a,p,_=self.prepare();x=self.s.stage(a,p);y=self.s.verify(a,p,x);calls=iter([False,True])
  with self.assertRaises(ValueError):self.s.review(a,p,y,lambda:next(calls))
  self.assertIsNone(self.s.raw)
 def test_stale_and_forged_dependency(self):
  a,p,_=self.prepare();x=self.s.stage(a,p)
  fake=copy.deepcopy(x);fake["evidence"]["source_sha"]="0"*64
  with self.assertRaises(ValueError):self.s.verify(a,p,fake)
  a,p,_=self.prepare();x=self.s.stage(a,p);self.chat.add("user","Jednak nic nie twórz")
  with self.assertRaises(ValueError):self.s.verify(a,p,x)
 def test_incarnation_and_tamper(self):
  a,p,_=self.prepare();x=self.s.stage(a,p);self.host.rotate()
  with self.assertRaises(ValueError):self.s.verify(a,p,x)
  a,p,_=self.prepare();x=self.s.stage(a,p);self.s.raw+=b"bad"
  with self.assertRaises(ValueError):self.s.verify(a,p,x)
if __name__=="__main__":unittest.main(verbosity=2)
