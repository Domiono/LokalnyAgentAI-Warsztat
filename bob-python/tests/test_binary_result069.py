import base64,contextlib,hashlib,io,json,os,sys,subprocess,tempfile,time,tracemalloc,unittest,urllib.request,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from unittest.mock import patch
from agent import Workspace,Memory
import gui,media_result069,scene_render066
from glb_alias_validation_fixture069 import make,Q,verify_bundle

class TestBinaryResult069(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.raw=make()["prop.glb"]
  cls.recipe=scene_render066.recipe(cls.raw,"threequarter","studio")
  cls.archive,cls.preview=scene_render066.prepare_archive(cls.raw,cls.recipe)
 def test_actual_persistence_phase_memory(self):
  raw,png,blob=self.raw,self.preview,self.archive
  anchor={"kind":"local_scene_render066","job_id":"a"*24,"recipe":self.recipe,"archive_sha256":hashlib.sha256(blob).hexdigest()}
  peaks={}
  for which in ("old","new"):
   with tempfile.TemporaryDirectory() as td,patch.object(Path,"home",return_value=Path(td)):
    state=gui.State(Workspace(td),Memory(str(Path(td)/"memory.sqlite")),gui.PhotoOnlyModel())
    try:
     state.chat.add("user",Q)
     with media_result069.browser():
      tracemalloc.start();started=time.perf_counter()
      if which=="old":
       result=state.chat.result("Geometry",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
      else:result=state.chat.result("Geometry",anchor=anchor,media_bytes069=(png,blob))
      filtered=gui.browser_media_result066(result);elapsed=time.perf_counter()-started;peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
     mid=filtered["history"][-1]["media_id"]
     self.assertNotIn("model_archive",filtered);self.assertNotIn("photo_image",filtered)
     self.assertEqual(state.chat.download_archive066(mid),blob)
     self.assertEqual(state.chat._preview_row066(mid)[0],png)
     peaks[which]=(peak,elapsed)
    finally:state.m.db.close()
  print("Binary persistence069",json.dumps(dict(archive_bytes=len(blob),preview_bytes=len(png),peak_and_seconds=peaks)),flush=True)
  self.assertGreater(peaks["old"][0]-peaks["new"][0],6*1024*1024)
 def test_scope_and_legacy_direct(self):
  with tempfile.TemporaryDirectory() as td,patch.object(Path,"home",return_value=Path(td)):
   state=gui.State(Workspace(td),Memory(":memory:"),gui.PhotoOnlyModel())
   p=Path(td)/"prop.glb";p.write_bytes(self.raw)
   try:
    direct=state.action("chat_send",{"text":Q});archive=base64.b64decode(direct["model_archive"]);verify_bundle(archive,self.raw);self.assertEqual(base64.b64decode(direct["photo_image"]),self.preview)
    with media_result069.browser():
     hidden=state.action("chat_send",{"text":Q});self.assertNotIn("model_archive",hidden);self.assertNotIn("photo_image",hidden)
     mid=hidden["history"][-1]["media_id"];verify_bundle(state.chat.download_archive066(mid),self.raw)
    with self.assertRaises(RuntimeError):
     with media_result069.browser():raise RuntimeError("scope must reset")
    direct=state.action("chat_send",{"text":Q});verify_bundle(base64.b64decode(direct["model_archive"]),self.raw)
    self.assertEqual(p.read_bytes(),self.raw)
   finally:state.m.db.close()
 def test_actual_http_handler_no_large_base64(self):
  # Run actual loopback server and persist genuine GLB output with instrumented
  # counters; no replacement encoder, model, route, archive, or renderer.
  script=r'''
import os,base64,json
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel())
orig_e=base64.b64encode;orig_d=base64.b64decode
def observed(op,fn,x,*a,**kw):
 if len(x)>1024*1024:
  with (root/"base64-observed.txt").open("a") as out:out.write(op+" "+str(len(x))+"\n")
 return fn(x,*a,**kw)
base64.b64encode=lambda x,*a,**kw:observed("encode",orig_e,x,*a,**kw)
base64.b64decode=lambda x,*a,**kw:observed("decode",orig_d,x,*a,**kw)
serve(s,no_browser=True)
'''
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);(d/"prop.glb").write_bytes(self.raw)
   env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
   p=subprocess.Popen([sys.executable,"-c",script],cwd=Path(__file__).resolve().parents[1],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
   try:
    url,token=p.stdout.readline().strip().split("adres: ",1)[1].split("#")
    def request(name,body):
     req=urllib.request.Request(url+"api/"+name,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
     with urllib.request.urlopen(req,timeout=120) as r:return r.read()
    for name in ("chat_send","chat_stream"):
     payload=request(name,{"text":Q})
     if name=="chat_stream":result=next(json.loads(line)["result"] for line in payload.splitlines() if "result" in json.loads(line))
     else:result=json.loads(payload)
     self.assertNotIn("model_archive",result);self.assertNotIn("photo_image",result);mid=result["history"][-1]["media_id"]
     verify_bundle(request("chat_archive",{"id":mid}),self.raw)
    self.assertFalse((d/"base64-observed.txt").exists());self.assertEqual((d/"prop.glb").read_bytes(),self.raw)
    request("close",{});p.communicate(timeout=20);self.assertEqual(p.returncode,0)
    print("Actual loopback chat_send+chat_stream persisted exact GLB and no >1MiB base64 conversions",flush=True)
   finally:
    if p.poll() is None:
     p.terminate()
     try:p.communicate(timeout=10)
     except subprocess.TimeoutExpired:p.kill();p.communicate(timeout=10)
    if p.stdout is not None and not p.stdout.closed:p.stdout.close()
    if p.stderr is not None and not p.stderr.closed:p.stderr.close()
if __name__=="__main__":unittest.main()
