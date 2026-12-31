import os,sys,pathlib,tempfile,unittest,copy,json,zipfile,io
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/"recovery069"/"exact-source"/"bob-python"))
sys.path.insert(0,str(here.parent/"autonomy"))
from fixtures070 import png
import gui
from agent import Workspace,Memory
import composite_host070 as h,flow_app as f,goal_contract068 as c
from test_rebuilt070 import n,expr,cmp,select,goal,vals
TEXT="Zrób mi lokalny kalkulator przygotowania etykiet. Najpierw sprawdź Plan.csv i Logo.png; plan ma mieć 2 kolumny, logo co najmniej 300 na 200. Potem podam liczbę produktów, etykiety na sztukę, dodatkowy zapas i liczbę dostępnych etykiet. Pokaż ile potrzebuję, ile zostanie i czy wystarczy."
READ="Podaj liczbę rekordów Plan.csv i rozdzielczość Logo.png."
CRIT="Czy te wyniki spełniają warunki: Plan.csv ma dokładnie 2 kolumny i Logo.png ma co najmniej 300 x 200?"
G=goal("Plan etykiet",[
 n("items","Produkty","1","10000",True),n("per","Etykiety na sztukę","1","20",True),n("reserve","Dodatkowe etykiety","0","1000",True),n("stock","Dostępne etykiety","0","100000",True),expr("needed","items * per + reserve"),expr("free","stock - needed"),cmp("enough","stock","needed","gte"),select("status","enough","Wystarczy","Brak etykiet")],[("needed","Potrzeba"),("free","Zapas"),("status","Ocena")])
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.project=self.root/"project";self.project.mkdir()
  self.files={"Plan.csv":b"Nazwa,Sztuki\nTestA,2\nTestB,3\n","Logo.png":png()};self.reset_files()
  self.key=os.urandom(32);self.db=self.root/"chat.sqlite";self.open()
 def reset_files(self):
  for n,b in self.files.items():(self.project/n).write_bytes(b)
 def open(self):
  self.mem=Memory(str(self.db));self.state=gui.State(Workspace(self.project),self.mem,NoModel());self.host=h.Composite(self.state,self.key,enabled=True)
 def tearDown(self):
  self.assertEqual({q.name:q.read_bytes() for q in self.project.iterdir()},self.files);self.mem.db.close();self.tmp.cleanup()
 def begin(self):return self.host.begin(TEXT,READ,CRIT,G,explicit_event=True)
 def read(self):
  a=self.begin();r=self.host.read(a["token"],explicit_selection=True);return a,r
 def candidate(self):
  a,r=self.read();v=self.host.create_candidate(a["token"],copy.deepcopy(G),explicit_selection=True);return a,r,v
 def test_actual_cross_module_receipt_progress_and_artifact(self):
  a=self.begin();events=[]
  r=self.host.read(a["token"],explicit_selection=True,progress=events.append)
  self.assertEqual([x["status"] for x in r["read_steps"]],["verified"]*4)
  self.assertEqual(len(r["receipt"]["sources"]),2);self.assertEqual(len(r["receipt"]["criteria_receipts"]),2)
  v=self.host.create_candidate(a["token"],G,explicit_selection=True,progress=events.append)
  self.assertEqual([x["status"] for x in v["steps"]],["verified","verified","awaiting_approval"])
  self.assertEqual(v["prerequisite_receipt_sha"],c.digest(r["receipt"]))
  self.assertEqual({e["goal_sha"] for e in events},{v["common_goal_sha"]})
  self.assertEqual([e["event"] for e in events if e["phase"]=="candidate"],["started","verified","started","verified","started","awaiting_approval"])
  self.assertEqual(self.state.chat.history()[-1]["role"],"user")
  k=self.host.keep(a["token"],v["token"],v["source_sha"],explicit_keep=True)
  self.assertEqual(k["prerequisite_receipt_sha"],v["prerequisite_receipt_sha"]);self.assertEqual(k["common_goal_sha"],v["common_goal_sha"])
  raw,archive,anchor=self.host.pilot.host.read(self.state.chat,k["id"],True)
  self.assertEqual(raw,f.create(G,c.digest(G))[0])
  with zipfile.ZipFile(io.BytesIO(archive)) as z:
   self.assertEqual(z.namelist(),["app.html","goal.json","receipt.json"])
   self.assertNotIn(b"TestA",z.read("app.html"))
  self.assertEqual(vals(G,{"items":"100","per":"2","reserve":"10","stock":"220"}),["210","10","Wystarczy"])
  self.assertEqual(vals(G,{"items":"30","per":"3","reserve":"5","stock":"90"}),["95","-5","Brak etykiet"])
  out=here/"proof";(out/"labels.html").write_bytes(raw);(out/"labels-cross-receipt.json").write_text(c.canonical({"read":r["receipt"],"candidate":v["receipt"],"steps":v["steps"],"events":events}))
 def test_criterion_and_changed_source_hold(self):
  (self.project/"Plan.csv").write_bytes(b"A,B,C\n1,2,3\n")
  a=self.begin()
  with self.assertRaises(h.Hold):self.host.read(a["token"],explicit_selection=True)
  self.reset_files()
  a,r=self.read();(self.project/"Plan.csv").write_bytes(b"Nazwa,Sztuki\nChanged,9\n")
  with self.assertRaises(h.Hold):self.host.create_candidate(a["token"],G,explicit_selection=True)
  self.reset_files()
  a,r=self.read()
  def late(e):
   if e["phase"]=="candidate" and e["event"]=="awaiting_approval":(self.project/"Plan.csv").write_bytes(b"Nazwa,Sztuki\nLate,7\n")
  with self.assertRaises(h.Hold):self.host.create_candidate(a["token"],G,explicit_selection=True,progress=late)
  self.reset_files()
  a,r,v=self.candidate();(self.project/"Logo.png").write_bytes(b"changed")
  with self.assertRaises(h.Hold):self.host.keep(a["token"],v["token"],v["source_sha"],explicit_keep=True)
  self.reset_files()
 def test_cancel_new_turn_restart(self):
  a,r=self.read();stop=[False]
  def progress(e):
   if e["phase"]=="candidate" and e["event"]=="verified":stop[0]=True
  with self.assertRaises(h.Hold):self.host.create_candidate(a["token"],G,explicit_selection=True,progress=progress,cancelled=lambda:stop[0])
  a,r,v=self.candidate();self.host.legacy("chat_send",{"text":"Oblicz 2+3"})
  with self.assertRaises(h.Hold):self.host.keep(a["token"],v["token"],v["source_sha"],explicit_keep=True)
  a,r,v=self.candidate();rows=self.state.chat.history();self.mem.db.close();self.open();self.assertEqual(self.state.chat.history(),rows)
  with self.assertRaises(h.Hold):self.host.keep(a["token"],v["token"],v["source_sha"],explicit_keep=True)
 def test_feature_off_and_forged_receipt(self):
  off=h.Composite(self.state,self.key)
  with self.assertRaises(ValueError):off.begin(TEXT,READ,CRIT,G,explicit_event=True)
  self.assertEqual(off.legacy("info",{}),self.state.action("info",{}))
  a,r=self.read();raw=self.host.store.load();env=json.loads(raw);env["payload"]["steps"][0]["result"]["evidence"]["source_sha"]="0"*64
  self.assertTrue(self.host.store.cas(raw,c.canonical(env)))
  with self.assertRaises(h.Hold):self.host.create_candidate(a["token"],G,explicit_selection=True)
if __name__=="__main__":unittest.main(verbosity=2)
