import os,sys,pathlib,tempfile,unittest,copy,json,zipfile,io,subprocess,hashlib,html.parser,base64
here=pathlib.Path(__file__).resolve().parent
import flow_program070 as p,flow_graph070 as g,goal_contract068 as c,docx_program069 as docx
from flow_program_fixture070 import TRIP
class Scripts(html.parser.HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=False);self.s=[];self.current=None
 def handle_starttag(self,tag,attrs):
  if tag=="script":self.current=[];self.s.append(self.current)
 def handle_data(self,data):
  if self.current is not None:self.current.append(data)
 def handle_endtag(self,tag):
  if tag=="script":self.current=None
def node_values(raw,inputs):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:html=z.read("assets/app.html")
 scripts=Scripts();scripts.feed(html.decode());assert len(scripts.s)==2
 spec=json.loads("".join(scripts.s[0]));runtime="".join(scripts.s[1]).encode()
 assert hashlib.sha256(runtime).hexdigest()==g.RUNTIME_SHA
 assert ("sha256-"+base64.b64encode(bytes.fromhex(g.RUNTIME_SHA)).decode()).encode() in html
 with tempfile.TemporaryDirectory() as td:
  d=pathlib.Path(td);(d/"runtime.js").write_bytes(runtime);(d/"harness.js").write_text('const f=require("./runtime.js"),q=JSON.parse(require("fs").readFileSync(0,"utf8"));try{process.stdout.write(JSON.stringify({ok:true,rows:f.evaluate(q.spec,q.inputs)}))}catch(e){process.stdout.write(JSON.stringify({ok:false,error:e.message}))}')
  out=subprocess.run(["node",str(d/"harness.js")],input=json.dumps({"spec":spec,"inputs":inputs}),cwd=d,text=True,capture_output=True,timeout=5,check=True)
  return json.loads(out.stdout)
class T(unittest.TestCase):
 def test_generic_source_actual_runtime(self):
  raw=p.source_archive(TRIP);self.assertEqual(p.source_goal(raw),TRIP);self.assertTrue(p.valid_archive(raw,p.anchor(raw,"source_ready")))
  for inputs,expected in [({"people":"4","food":"35.5","travel":"200","reserve":"20","budget":"400"},["142","362","38","W budżecie"]),({"people":"2","food":"0.1","travel":"0.2","reserve":"0","budget":"0.4"},["0.2","0.4","0","W budżecie"]),({"people":"3","food":"50","travel":"100","reserve":"25","budget":"200"},["150","275","-75","Ponad budżet"])]:
   r=node_values(raw,inputs);self.assertTrue(r["ok"],r);self.assertEqual([x["value"] for x in r["rows"]],expected)
  self.assertFalse(node_values(raw,{"people":"2.5","food":"1","travel":"2","reserve":"0","budget":"4"})["ok"])
 def test_tamper_and_invalid_graph(self):
  raw=p.source_archive(TRIP);out=io.BytesIO()
  with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(out,"w") as w:
   for n in z.namelist():w.writestr(n,z.read(n)+(b"x" if n.endswith(".java") else b""))
  self.assertIsNone(p.source_goal(out.getvalue()));self.assertFalse(p.valid_archive(out.getvalue(),p.anchor(out.getvalue(),"source_ready")))
  for mutate in [lambda g:g.update(network="public_read"),lambda g:g["nodes"].append({"id":"x","op":"shell","command":"echo x"}),lambda g:g["nodes"][5].update(expression="total + 1"),lambda g:g["nodes"][5].update(expression="missing + 1"),lambda g:g["nodes"][0].update(label="</script>")]:
   goal=copy.deepcopy(TRIP);mutate(goal)
   with self.assertRaises(ValueError):p.source_archive(goal)
 def test_actual_sdk_signed_apk(self):
  if not docx.toolchain_status():
   if os.getenv("BOB_FLOW_REQUIRE_APK")=="1":self.fail("trusted configured SDK required")
   self.skipTest("local trusted SDK/JDK unavailable")
  raw=p.source_archive(TRIP);built=p.build_archive(raw);a=p.anchor(built,"apk_ready",raw);apk=p.verified_apk(built,a);self.assertIsNotNone(apk)
  tc=docx.toolchain()
  with tempfile.TemporaryDirectory() as td:
   d=pathlib.Path(td);file=d/"test.apk";file.write_bytes(apk)
   sig=subprocess.run([str(tc["java"]),"-jar",str(tc["signer"]),"verify","--print-certs",str(file)],capture_output=True,text=True,check=True,timeout=30)
   badging=subprocess.run([str(tc["aapt2"]),"dump","badging",str(file)],capture_output=True,text=True,check=True,timeout=30)
   self.assertIn("Signer #1 certificate SHA-256 digest:",sig.stdout);self.assertIn("package: name='"+p.package_for(TRIP)+"'",badging.stdout);self.assertNotIn("uses-permission:",badging.stdout)
  with zipfile.ZipFile(io.BytesIO(built)) as z:
   proof=json.loads(z.read("build-proof.json"));self.assertFalse(proof["device_tested"]);self.assertFalse(proof["installed"]);self.assertEqual(proof["source_sha"],p.digest(raw))
if __name__=="__main__":unittest.main(verbosity=2)
