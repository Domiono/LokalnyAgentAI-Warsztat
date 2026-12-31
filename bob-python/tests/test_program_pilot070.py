import os,sys,pathlib,tempfile,unittest,copy,json
here=pathlib.Path(__file__).resolve().parent
import gui
from agent import Workspace,Memory
import program_pilot070 as p,flow_program070 as f
from unittest.mock import patch
from test_flow_program070 import TRIP,node_values
TEXT="Zrób mi program na Androida do planowania wydatków wyjazdu: osoby, jedzenie na osobę, przejazd, zapas i budżet. Pokaż razem, ile zostanie i czy mieszczę się w budżecie."
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.project=self.root/"project";self.project.mkdir();(self.project/"keep.txt").write_bytes(b"untouched");self.db=self.root/"chat.sqlite";self.key=os.urandom(32);self.open()
 def open(self):
  self.mem=Memory(str(self.db));self.state=gui.State(Workspace(self.project),self.mem,NoModel());self.p=p.ProgramPilot070(self.state,self.key,enabled=True)
 def tearDown(self):
  self.assertEqual({q.name:q.read_bytes() for q in self.project.iterdir()},{"keep.txt":b"untouched"});self.mem.db.close();self.tmp.cleanup()
 def review(self):
  a=self.p.prepare(TEXT,TRIP,explicit_event=True);return self.p.select(a["token"],copy.deepcopy(TRIP),explicit_selection=True)
 def keep(self):
  r=self.review();return self.p.keep(r["token"],r["source_sha"],explicit_keep=True)
 def test_featureoff_and_actual_legacy(self):
  off=p.ProgramPilot070(self.state)
  with self.assertRaises(p.Hold):off.prepare(TEXT,TRIP,explicit_event=True)
  self.assertEqual(off.legacy("info",{}),self.state.action("info",{}))
  self.assertIn("5",self.p.legacy("chat_send",{"text":"Oblicz 2+3"})["answer"])
 def test_actual_review_keep_recovery(self):
  a=self.p.prepare(TEXT,TRIP,explicit_event=True);self.assertEqual(a["status"],"advisory_only");events=[]
  r=self.p.select(a["token"],copy.deepcopy(TRIP),explicit_selection=True,progress=events.append)
  self.assertEqual([x["status"] for x in r["steps"]],["verified","verified","awaiting_approval"])
  self.assertEqual(self.state.chat.history()[-1]["role"],"user")
  k=self.p.keep(r["token"],r["source_sha"],explicit_keep=True);self.assertEqual(k["status"],"source_ready")
  raw=self.p.saved_source(k["id"],explicit_event=True);self.assertEqual(raw,f.source_archive(TRIP))
  self.assertEqual([x["value"] for x in node_values(raw,{"people":"4","food":"35.5","travel":"200","reserve":"20","budget":"400"})["rows"]],["142","362","38","W budżecie"])
  history=self.state.chat.history();self.mem.db.close();self.open();self.assertEqual(self.state.chat.history(),history)
  with self.assertRaises(p.Hold):self.p.saved_source(k["id"])
  self.assertEqual(self.p.saved_source(k["id"],explicit_event=True),raw)
  with self.assertRaises(p.Hold):self.p.keep(r["token"],r["source_sha"],explicit_keep=True)
 def test_stale_cancel_and_tamper(self):
  a=self.p.prepare(TEXT,TRIP,explicit_event=True);fake=copy.deepcopy(TRIP);fake["nodes"][5]["expression"]="people + food"
  with self.assertRaises(p.Hold):self.p.select(a["token"],fake,explicit_selection=True)
  a=self.p.prepare(TEXT,TRIP,explicit_event=True)
  stop=[False]
  def progress(e):
   if e["id"]=="create" and e["event"]=="verified":stop[0]=True
  with self.assertRaises(p.Hold):self.p.select(a["token"],TRIP,explicit_selection=True,progress=progress,cancelled=lambda:stop[0])
  r=self.review();self.p.legacy("chat_send",{"text":"Oblicz 2+3"})
  with self.assertRaises(p.Hold):self.p.keep(r["token"],r["source_sha"],explicit_keep=True)
  k=self.keep()
  with self.state.chat.db:self.state.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"evil",k["id"]))
  with self.assertRaises(p.Hold):self.p.saved_source(k["id"],explicit_event=True)
 def test_build_hold_and_exact_provenance_prune(self):
  with self.state.chat.db:self.state.chat.db.execute("INSERT INTO chat_options(name,value) VALUES(?,?)",("flowXprogramXreceipt070Xunrelated","preserved"))
  k=self.keep()
  self.assertEqual(self.state.chat.db.execute("SELECT value FROM chat_options WHERE name=?",("flowXprogramXreceipt070Xunrelated",)).fetchone()[0],"preserved")
  with self.assertRaises(p.Hold):self.p.build_saved(k["id"])
  with patch.object(f,"toolchain_status",return_value=False),patch.object(f,"build_archive",side_effect=AssertionError("no compiler")):
   r=self.p.build_saved(k["id"],explicit_build=True);self.assertEqual(r["status"],"source_ready");self.assertFalse(r["apk_ready"])
  # Simulate scope change during toolchain preflight, compiler may not run.
  def stale_preflight():
   self.state.chat.add("user","Zmiana przed kompilacją")
   return True
  with patch.object(f,"toolchain_status",side_effect=stale_preflight),patch.object(f,"build_archive",side_effect=AssertionError("stale must not compile")):
   with self.assertRaises(p.Hold):self.p.build_saved(k["id"],explicit_build=True)
  # Simulate another turn while exact compiler result is in flight; no user app executed.
  def late(source):
   self.state.chat.add("user","Inny cel")
   return b"synthetic-completion"
  with patch.object(f,"toolchain_status",return_value=True),patch.object(f,"build_archive",side_effect=late),patch.object(f,"verified_apk",return_value=b"synthetic-test-proof"):
   with self.assertRaises(p.Hold):self.p.build_saved(k["id"],explicit_build=True)
 def test_wrong_project_and_host_key(self):
  k=self.keep()
  with tempfile.TemporaryDirectory() as d:
   old=self.state.w.root;self.state.w.root=pathlib.Path(d)
   with self.assertRaises(p.Hold):self.p.saved_source(k["id"],explicit_event=True)
   self.state.w.root=old
  self.mem.db.close();self.key=os.urandom(32);self.open()
  with self.assertRaises(p.Hold):self.p.saved_source(k["id"],explicit_event=True)
 def test_foreign_callbacks_do_not_cancel_newer_owned_slot(self):
  old=self.p.prepare(TEXT,TRIP,explicit_event=True)
  prior=self.p.pending
  with self.assertRaises((ValueError,TypeError,KeyError)):self.p.prepare(TEXT,{},explicit_event=True)
  self.assertIs(self.p.pending,prior)
  review=self.p.select(old["token"],TRIP,explicit_selection=True)
  a=self.p.prepare(TEXT,TRIP,explicit_event=True);active=self.p.pending
  with self.assertRaises(p.Hold):self.p.select(old["token"],TRIP,explicit_selection=True)
  with self.assertRaises(p.Hold):self.p.keep(review["token"],review["source_sha"],explicit_keep=True)
  self.assertIs(self.p.pending,active)
  r=self.p.select(a["token"],TRIP,explicit_selection=True);active=self.p.pending
  with self.assertRaises(p.Hold):self.p.keep(review["token"],review["source_sha"],explicit_keep=True)
  self.assertIs(self.p.pending,active)
  k=self.p.keep(r["token"],r["source_sha"],explicit_keep=True);self.assertEqual(self.p.saved_source(k["id"],explicit_event=True),f.source_archive(TRIP))
  a=self.p.prepare(TEXT,TRIP,explicit_event=True);r=self.p.select(a["token"],TRIP,explicit_selection=True)
  with self.assertRaises(p.Hold):self.p.keep(r["token"],"0"*64,explicit_keep=True)
  self.assertIsNone(self.p.pending)
  old=self.p.prepare(TEXT,TRIP,explicit_event=True);new=[None]
  def replace_slot(event):
   if new[0] is None:new[0]=self.p.prepare(TEXT,TRIP,explicit_event=True)
  with self.assertRaises(p.Hold):self.p.select(old["token"],TRIP,explicit_selection=True,progress=replace_slot)
  self.assertEqual(self.p.pending[2],new[0]["token"])
  fresh=self.p.select(new[0]["token"],TRIP,explicit_selection=True);self.assertFalse(fresh["saved"])
if __name__=="__main__":unittest.main(verbosity=2)
