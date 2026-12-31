import copy,os,pathlib,tempfile,unittest,zipfile,io,json,time
from agent import Workspace,Memory
import gui
import goal_contract068 as c
import geometry_chat_pilot as gp
from revision_pilot070 import RevisionPilot,revise,measurements
P=pathlib.Path(__file__).parent;ENGINE=P.parent/"geometry"/"geometry.mjs";OUT=P/"scratch";OUT.mkdir(exist_ok=True)
def box(s):return {"op":"box","size":list(s)}
def cyl(h,r,t=None):return {"op":"cylinder","height":h,"radiusLow":r,"radiusHigh":r if t is None else t,"segments":64}
def sph(r):return {"op":"sphere","radius":r,"segments":32}
def shift(x,y,z,s):return {"op":"translate","value":[x,y,z],"shape":s}
def combine(op,*s):return {"op":op,"shapes":list(s)}
def ray(x,y,z,hit):return {"origin":[x,y,z],"axis":2,"direction":-1,"hit":hit}
def measure(x,y,z,distance):return {"origin":[x,y,z],"axis":2,"direction":-1,"distance":distance}
def goal(shape,bounds,genus,vol,rays,mat=None):
 return {"geometry":{"schema":"bob.csg.1","units":"m","shape":shape,"material":mat or {"baseColor":[.37,.52,.63],"metallic":.12,"roughness":.7}},"proof":{"bounds":bounds,"genus":genus,"volume_range":vol,"rays":rays}}
def change(a,path,value):
 from revision_pilot070 import get
 return {"path":path,"before_sha":c.digest(get(a["geometry"],path)),"value":value}
def cases():
 ring=goal(combine("difference",cyl(.12,.2),shift(-.08,0,0,cyl(.25,.03)),shift(.08,0,0,cyl(.25,.03))),
  [[-.2,-.2,-.06],[.2,.2,.06]],2,[.013,.015],[ray(-.08,0,.4,False),ray(.08,0,.4,False),ray(.12,0,.4,True)])
 rp=copy.deepcopy(ring["proof"]);rp["rays"][-1]["hit"]=False
 changes=[change(ring,["shape","shapes",2,"shape","radiusLow"],.05),change(ring,["shape","shapes",2,"shape","radiusHigh"],.05)]
 cup=goal(combine("difference",cyl(.30,.12,.18),shift(0,0,.025,cyl(.28,.085,.14))),
  [[-.18,-.18,-.15],[.18,.18,.15]],0,[.01,.016],[ray(0,0,.4,True)])
 cp=copy.deepcopy(cup["proof"]);cp["volume_range"]=[.01,.017]
 ball=goal(combine("union",sph(.15),shift(.18,0,0,sph(.12))),
  [[-.15,-.15,-.15],[.30,.15,.15]],0,[.018,.024],[ray(.28,0,.4,True)])
 bp=copy.deepcopy(ball["proof"]);bp["bounds"][1][0]=.24;bp["volume_range"]=[.015,.023];bp["rays"][-1]["hit"]=False
 return [
 ("ring","Niski okrągły obiekt dekoracyjny, średnica 40 cm, wysokość 12 cm, dwie dziury 6 cm oddalone od środka po 8 cm. Materiał matowy.",ring,"Powiększ tylko prawy otwór do średnicy 10 cm.",changes,rp,[measure(.12,0,.4,None),measure(-.08,0,.4,None)]),
 ("cup","Pojemnik stożkowy o wysokości 30 cm, promienie 12 i 18 cm, otwarta góra i dno 3,5 cm. Matowy materiał.",cup,"Zwiększ grubość dna do 5 cm, nie zmieniaj zewnętrznych wymiarów.",[change(cup,["shape","shapes",1,"value",2],.04)],cp,[measure(0,0,.4,.5)]),
 ("joined","Dwie połączone kule o promieniach 15 i 12 cm z przesunięciem środków 18 cm, matowy materiał.",ball,"Przesuń mniejszą kulę bliżej, środki 12 cm, powierzchnia bardziej gładka.",[change(ball,["shape","shapes",1,"value",0],.12),change(ball,["material","roughness"],.4)],bp,[measure(.28,0,.4,None),measure(0,0,.4,.25)])]
class NoModel:
 def complete(self,*arg):raise AssertionError("no local model")
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.project=self.root/"project";self.project.mkdir();(self.project/"keep.txt").write_bytes(b"untouched")
  self.key=os.urandom(32);self.clock=[0.0];self.mem=Memory(str(self.root/"chat.sqlite"))
  self.state=gui.State(Workspace(self.project),self.mem,NoModel());self.p=RevisionPilot(self.state,self.key,ENGINE,enabled=True,clock=lambda:self.clock[0])
 def tearDown(self):
  self.assertEqual({q.name:q.read_bytes() for q in self.project.iterdir()},{"keep.txt":b"untouched"});self.mem.db.close();self.tmp.cleanup()
 def create(self,text,a):
  R=self.p.advisory(text,a,explicit_event=True);R=self.p.select(R["token"],a,explicit_event=True);K=self.p.keep(R["token"],R["archive_sha"],explicit_event=True)
  return K["id"],R["archive_sha"]
 def test_three_unseen_actual_revisions(self):
  self.p.clock=time.monotonic
  for name,text,a,rewrite,changes,proof,checks in cases():
   with self.subTest(name=name):
    start=time.monotonic();mid,oldsha=self.create(text,a);_,_,before,_=self.p.read(mid);base_time=time.monotonic()-start
    start=time.monotonic();a0=self.p.advisory_revision(rewrite,mid,oldsha,changes,proof,checks,explicit_event=True)
    self.assertFalse(a0["saved"]);self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],2*cases().index((name,text,a,rewrite,changes,proof,checks))+1)
    r=self.p.select_revision(a0["token"],changes,proof,checks,explicit_event=True)
    self.assertEqual([x["status"] for x in r["steps"]],["verified","verified","awaiting_approval"])
    k=self.p.keep_revision(r["token"],r["archive_sha"],explicit_event=True);revision_time=time.monotonic()-start;self.assertEqual(k["status"],"revision_ready")
    self.assertEqual(self.p.auth.open(k["receipt_auth"]),k["receipt"])
    self.assertEqual(k["receipt"]["source_sha"],oldsha);self.assertEqual(self.p.read(mid)[2],before)
    _,_,after,_=self.p.read(k["id"]);self.assertNotEqual(before,after)
    oldplan=gp.unpack(before)[3];newplan=gp.unpack(after)[3];self.assertEqual(newplan,revise(oldplan,changes,proof))
    self.assertEqual(measurements(after,newplan,checks),r["measurements"])
    for phase,archive in (("before",before),("after",after)):
     with zipfile.ZipFile(io.BytesIO(archive)) as z:
      for n in ("model.glb","receipt.json","report.json"):
       (OUT/f"{name}-{phase}.{n}").write_bytes(z.read(n))
      p=json.loads(z.read("plan.json"));(OUT/f"{name}-{phase}.json").write_text(c.canonical(p["geometry"]))
    grant=self.p.begin(k["id"],"export_glb",explicit_event=True);data,m=self.p.consume(grant,"export_glb");self.assertEqual(m,"model/gltf-binary")
    self.assertEqual(gp.sha(data),r["proof"]["glb_sha"])
    print("REVISION PASS",name,"base_seconds",round(base_time,3),"revision_seconds",round(revision_time,3),"triangles",r["proof"]["triangles"],"volume",r["proof"]["volume"],"measurements",r["measurements"],flush=True)
 def test_ambiguous_stale_wrong_approval(self):
  name,text,a,rewrite,changes,proof,checks=cases()[0];mid,oldsha=self.create(text,a)
  bad=copy.deepcopy(changes);bad[0]["before_sha"]="0"*64
  with self.assertRaises(ValueError):self.p.advisory_revision(rewrite,mid,oldsha,bad,proof,checks,explicit_event=True)
  with self.assertRaises(ValueError):self.p.advisory_revision(rewrite,mid,"0"*64,changes,proof,checks,explicit_event=True)
  bad=copy.deepcopy(changes);bad.append(copy.deepcopy(bad[0]))
  with self.assertRaises(ValueError):self.p.advisory_revision(rewrite,mid,oldsha,bad,proof,checks,explicit_event=True)
  r=self.p.advisory_revision(rewrite,mid,oldsha,changes,proof,checks,explicit_event=True)
  with self.assertRaises(ValueError):self.p.select(r["token"],r["outcome"],explicit_event=True)
  wrong=copy.deepcopy(checks);wrong[0]["distance"]=.2
  with self.assertRaises(ValueError):self.p.select_revision(r["token"],changes,proof,wrong,explicit_event=True)
 def test_actual_ray_hold_and_cancel(self):
  _,text,a,rewrite,changes,proof,checks=cases()[1];mid,oldsha=self.create(text,a)
  wrong=[measure(0,0,.4,.12)]
  r=self.p.advisory_revision(rewrite,mid,oldsha,changes,proof,wrong,explicit_event=True)
  with self.assertRaises(ValueError):self.p.select_revision(r["token"],changes,proof,wrong,explicit_event=True)
  # A failed advisory adds a user turn, so the prior kept result is no longer immediate;
  # reset test conversation by creating a fresh kept version from explicit new requested model.
  mid2,sha2=self.create(text,a)
  r=self.p.advisory_revision(rewrite,mid2,sha2,changes,proof,checks,explicit_event=True)
  with self.assertRaises(ValueError):self.p.select_revision(r["token"],changes,proof,checks,explicit_event=True,cancelled=lambda:True)
  self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],2)
 def test_source_tampered_before_keep(self):
  _,text,a,rewrite,changes,proof,checks=cases()[2];mid,oldsha=self.create(text,a)
  r=self.p.advisory_revision(rewrite,mid,oldsha,changes,proof,checks,explicit_event=True)
  r=self.p.select_revision(r["token"],changes,proof,checks,explicit_event=True)
  self.state.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"tamper",mid));self.state.chat.db.commit()
  with self.assertRaises(ValueError):self.p.keep_revision(r["token"],r["archive_sha"],explicit_event=True)
  self.assertEqual(self.state.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],1)
if __name__=="__main__":unittest.main(verbosity=2)
