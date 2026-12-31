"""Real SQLite/loopback transport comparison. Exact PNGs and archives preserved."""
import os,sys,subprocess,tempfile,time,urllib.request,urllib.error,base64,json,unittest
from pathlib import Path
from large_preview_fixture068 import png,archive
from lazy_archive_fixture066 import png as small_png
SERVER=r'''
import os,sys,time,json,tracemalloc
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve,Handler
from large_preview_fixture068 import png,archive
from lazy_archive_fixture066 import png as small_png
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel())
large=png();small=small_png();a=archive(42)
mid=s.chat.add("assistant","QA stored large PNG",large,archive=a)
alias=s.chat.add("assistant","QA existing media alias",media_ref=mid)
s.chat.add("assistant","QA small PNG",small)
(root/"expected.png").write_bytes(large);(root/"expected-small.png").write_bytes(small);(root/"expected.zip").write_bytes(a)
(root/"ids.json").write_text(json.dumps({"large":mid,"alias":alias,"small":alias+1}))
# Instrument only actual request allocation in the synthetic child, not production.
old=Handler.do_POST
def measured(self):
 if self.path!="/api/chat_media":return old(self)
 tracemalloc.start();start=time.perf_counter()
 try:return old(self)
 finally:
  _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
  with (root/"trace.jsonl").open("a") as out:out.write(json.dumps({"peak":peak,"ms":(time.perf_counter()-start)*1000})+"\n")
Handler.do_POST=measured
serve(s,no_browser=True)
'''
class LargePreview(unittest.TestCase):
 def test_actual_wire_prediction_and_original_bytes(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
   here=Path(__file__).resolve().parent;cwd=here.parent if here.name=="tests" else here
   p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   try:
    url=p.stdout.readline().strip().split("adres: ",1)[1];base,token=url.split("/#",1);ids=json.loads((d/"ids.json").read_text())
    def call(action,body):
     req=urllib.request.Request(base+"/api/"+action,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
     try:
      with urllib.request.urlopen(req,timeout=60) as r:return r.status,r.headers,r.read()
     except urllib.error.HTTPError as e:return e.code,e.headers,e.read()
    old=call("chat_media",{"id":ids["large"],"preview_only":True})
    new=call("chat_media",{"id":ids["large"],"preview_only":True,"binary_large068":True})
    original=(d/"expected.png").read_bytes()
    self.assertEqual(old[0],200);self.assertEqual(new[0],200)
    self.assertEqual(base64.b64decode(json.loads(old[2])["data"]),original);self.assertEqual(new[2],original)
    self.assertEqual(new[1]["Content-Type"],"image/png");self.assertEqual(int(new[1]["Content-Length"]),len(original))
    self.assertEqual(new[1]["X-Bob-Preview-Width"],"2048");self.assertEqual(new[1]["X-Bob-Preview-Height"],"2048");self.assertEqual(new[1]["X-Bob-Has-Archive"],"1")
    self.assertGreater(len(old[2]),len(new[2])*1.3)
    alias=call("chat_media",{"id":ids["alias"],"preview_only":True,"binary_large068":True});self.assertEqual(alias[2],original)
    small=call("chat_media",{"id":ids["small"],"preview_only":True,"binary_large068":True});self.assertEqual(base64.b64decode(json.loads(small[2])["data"]),(d/"expected-small.png").read_bytes());self.assertNotIn("archive",json.loads(small[2]))
    self.assertEqual(call("chat_archive",{"id":ids["large"]})[2],(d/"expected.zip").read_bytes())
    self.assertEqual(call("chat_media",{"id":True,"preview_only":True,"binary_large068":True})[0],400)
    self.assertEqual(call("chat_media",{"id":999,"preview_only":True,"binary_large068":True})[0],400)
    self.assertEqual(call("close",{})[0],200);p.communicate(timeout=10);self.assertEqual(p.returncode,0)
    trace=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
    self.assertEqual(len(trace),6);self.assertGreater(trace[0]["peak"],trace[1]["peak"]*1.5)
    print(json.dumps({"png_bytes":len(original),"legacy_wire":len(old[2]),"binary_wire":len(new[2]),"legacy_server_peak":trace[0]["peak"],"binary_server_peak":trace[1]["peak"],"legacy_ms":trace[0]["ms"],"binary_ms":trace[1]["ms"],"png_exact":True}))
   finally:
    if p.poll() is None:p.terminate();p.wait(timeout=10)
if __name__=="__main__":unittest.main()
