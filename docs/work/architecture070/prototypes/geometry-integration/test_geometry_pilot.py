import copy,json,os,pathlib,tempfile,unittest,time,zipfile,io,base64,subprocess
from agent import Workspace,Memory
import gui
import goal_contract068 as c
import geometry_chat_pilot as gp
P=pathlib.Path(__file__).parent
ENGINE=P.parent/"geometry"/"geometry.mjs"
TEXT="Przygotuj ozdobną bryłę z kuli o promieniu 29 cm przeciętej prostopadłościanem 40 na 40 na 24 cm i otworem 15 cm na wylot przez środek. Matowy zielony materiał."
def csg():
 return {"geometry":{"schema":"bob.csg.1","units":"m","material":{"baseColor":[.24,.57,.31],"metallic":.15,"roughness":.7},"shape":{"op":"difference","shapes":[{"op":"intersection","shapes":[{"op":"sphere","radius":.29,"segments":32},{"op":"box","size":[.4,.4,.24]}]},{"op":"cylinder","height":.6,"radiusLow":.075,"radiusHigh":.075,"segments":64}]}},
 "proof":{"bounds":[[-.2,-.2,-.12],[.2,.2,.12]],"genus":1,"volume_range":[.028,.04],"rays":[{"origin":[0,0,.4],"axis":2,"direction":-1,"hit":False},{"origin":[.15,0,.4],"axis":2,"direction":-1,"hit":True}]}}
class NoModel:
 def complete(self,*arg):raise AssertionError("no local model")
class PilotTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.project=self.root/"project";self.project.mkdir();(self.project/"keep.txt").write_bytes(b"untouched")
  self.key=os.urandom(32);self.clock=[0.0];self.mem=Memory(str(self.root/"chat.sqlite"))
  self.state=gui.State(Workspace(self.project),self.mem,NoModel());self.p=gp.Pilot(self.state,self.key,ENGINE,enabled=True,clock=lambda:self.clock[0])
 def tearDown(self):
  self.assertEqual({q.name:q.read_bytes() for q in self.project.iterdir()},{"keep.txt":b"untouched"});self.mem.db.close();self.tmp.cleanup()
 def advisory(self,graph=None):return self.p.advisory(TEXT,csg() if graph is None else graph,explicit_event=True)
 def select(self):
  a=self.advisory();return self.p.select(a["token"],csg(),explicit_event=True)
 def keep(self):
  r=self.select();return self.p.keep(r["token"],r["archive_sha"],explicit_event=True)
 def test_feature_disabled_and_legacy(self):
  off=gp.Pilot(self.state,self.key,ENGINE)
  with self.assertRaises(gp.Hold):off.advisory(TEXT,csg(),explicit_event=True)
  self.assertEqual(off.legacy("chat_history",{}),self.state.action("chat_history",{}))
  self.assertEqual(self.state.chat.history(),[])
  self.assertIn("5",self.p.legacy("chat_send",{"text":"Oblicz 2+3"})["answer"])
 def test_actual_review_keep_preview_export(self):
  a=self.advisory();self.assertEqual(a["status"],"advisory_only")
  self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],0)
  r=self.p.select(a["token"],copy.deepcopy(csg()),explicit_event=True)
  self.assertEqual([x["status"] for x in r["steps"]],["verified","verified","awaiting_approval"])
  self.assertEqual(r["proof"]["genus"],1);self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],0)
  out=self.p.keep(r["token"],r["archive_sha"],explicit_event=True);mid=out["id"]
  self.assertEqual(self.state.chat.history()[-1]["role"],"assistant")
  for old in (lambda:self.state.chat.media(mid),lambda:self.state.chat.download_archive066(mid),lambda:self.state.chat.preview_media066(mid)):
   with self.assertRaises(ValueError):old()
  for act in ("preview","export_glb","export_zip"):
   g=self.p.begin(mid,act,explicit_event=True);b,mime=self.p.consume(g,act)
   self.assertTrue(b);self.assertEqual(g.archive_sha,r["archive_sha"])
   if act=="preview":self.assertEqual(b,r["preview"])
   elif act=="export_glb":self.assertEqual(gp.sha(b),r["proof"]["glb_sha"])
   else:
    self.assertEqual(gp.sha(b),r["archive_sha"]);proof=gp.unpack(b)[2];self.assertEqual(proof,r["proof"])
    with zipfile.ZipFile(io.BytesIO(b)) as z:
     (P/"new-shape.glb").write_bytes(z.read("model.glb"));(P/"new-shape.receipt.json").write_bytes(z.read("receipt.json"));(P/"new-shape.json").write_text(c.canonical(csg()["geometry"]));(P/"new-shape.report.json").write_text(c.canonical(proof))
   with self.assertRaises(ValueError):self.p.consume(g,act)
  with self.assertRaises(ValueError):self.p.keep(r["token"],r["archive_sha"],explicit_event=True)
 def test_stale_cancel_and_independent_scope(self):
  a=self.advisory();other=csg();other["proof"]["genus"]=0
  with self.assertRaises(gp.Hold):self.p.select(a["token"],other,explicit_event=True)
  a=self.advisory();with_wrong=csg();with_wrong["geometry"]["shape"]["shapes"][0]["shapes"][1]["size"][0]=.3
  with self.assertRaises(gp.Hold):self.p.select(a["token"],with_wrong,explicit_event=True)
  a=self.advisory();self.p.legacy("chat_send",{"text":"Oblicz 2+3"})
  with self.assertRaises(gp.Hold):self.p.select(a["token"],csg(),explicit_event=True)
  a=self.advisory()
  with self.assertRaises(gp.Hold):self.p.select(a["token"],csg(),explicit_event=True,cancelled=lambda:True)
  a=self.advisory();calls=[0]
  def cancel():calls[0]+=1;return calls[0]>=3
  with self.assertRaises(gp.Hold):self.p.select(a["token"],csg(),explicit_event=True,cancelled=cancel)
  self.assertGreaterEqual(calls[0],3);self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],0)
  r=self.select();self.clock[0]=31
  with self.assertRaises(gp.Hold):self.p.keep(r["token"],r["archive_sha"],explicit_event=True)
 def test_tamper_and_scope_hold(self):
  mid=self.keep()["id"];g=self.p.begin(mid,"export_zip",explicit_event=True)
  self.state.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"tamper",mid));self.state.chat.db.commit()
  with self.assertRaises(ValueError):self.p.consume(g,"export_zip")
  with self.assertRaises(ValueError):self.p.begin(mid,"preview",explicit_event=True)
 def test_size_and_semantic_holds(self):
  g=csg();g["geometry"]["shape"]={"op":"sphere","radius":.29,"segments":100}
  with self.assertRaises(ValueError):self.advisory(g)
  g=csg();g["proof"]["rays"][0]["hit"]=True;a=self.advisory(g)
  with self.assertRaises(ValueError):self.p.select(a["token"],g,explicit_event=True)
  with self.assertRaises(ValueError):gp.unpack(bytes(gp.CAP+1))
  self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],0)
 def test_existing_natural_chair_route_unchanged(self):
  r=self.p.legacy("chat_send",{"text":"zrób model 3d krzesła"});self.assertTrue(r.get("model_archive"))
  self.assertTrue(base64.b64decode(r["model_archive"]))
 def test_project_change_restart_and_pending_tamper(self):
  a=self.advisory();other=self.root/"other";other.mkdir();self.state.w.root=other
  with self.assertRaises(ValueError):self.p.select(a["token"],csg(),explicit_event=True)
  self.state.w.root=self.project;r=self.select();fresh=gp.Pilot(self.state,self.key,ENGINE,enabled=True,clock=lambda:self.clock[0])
  with self.assertRaises(ValueError):fresh.keep(r["token"],r["archive_sha"],explicit_event=True)
  r=self.select();scope,token,archive,proof=self.p.review
  self.p.review=(scope,token,archive+b"x",proof)
  with self.assertRaises(ValueError):self.p.keep(r["token"],r["archive_sha"],explicit_event=True)
 def test_unauthorized_engine_and_token(self):
  bad=self.root/"geometry.mjs";bad.write_text("throw Error('not trusted')")
  a=self.advisory();self.p.script=bad
  with self.assertRaises(ValueError):self.p.select(a["token"],csg(),explicit_event=True)
  self.p.script=ENGINE;a=self.advisory()
  with self.assertRaises(ValueError):self.p.select(a["token"]+"x",csg(),explicit_event=True)
  self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],0)
 def test_actual_spawned_worker_cancel_reaped(self):
  from unittest.mock import patch
  import subprocess
  real=subprocess.Popen;spawned=[];calls=[0]
  def create(*a,**kw):
   p=real(*a,**kw);spawned.append(p);return p
  def cancel():calls[0]+=1;return calls[0]>=2
  with patch.object(gp.subprocess,"Popen",create):
   with self.assertRaises(ValueError):gp.engine(ENGINE,csg(),cancel)
  self.assertEqual(len(spawned),1)
  self.assertIsNotNone(spawned[0].poll())
  self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],0)
if __name__=="__main__":unittest.main(verbosity=2)
