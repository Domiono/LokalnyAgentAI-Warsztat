import os,sys,pathlib,tempfile,unittest,copy,json,zipfile,io,subprocess,hashlib,base64,html.parser
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/"recovery069"/"exact-source"/"bob-python"))
import gui
from agent import Workspace,Memory
import flow_app as f,artifact_bridge as b,goal_contract068 as c
def n(id,label,lo="0",hi="1000000",integer=False):return {"id":id,"op":"number","label":label,"min":lo,"max":hi,"integer":integer}
def expr(id,expression):return {"id":id,"op":"formula","expression":expression}
def cmp(id,left,right,relation):return {"id":id,"op":"compare","left":left,"right":right,"relation":relation}
def select(id,condition,yes,no):return {"id":id,"op":"select","condition":condition,"yes":yes,"no":no}
def goal(title,nodes,outputs):return {"platform":"offline_browser","network":"none","title":title,"nodes":nodes,"outputs":[{"ref":ref,"label":label} for ref,label in outputs]}
PACK=goal("Masa paczek",[
 n("items","Liczba sztuk","1","1000",True),n("unit","Masa sztuki kg","0.001","100"),n("boxes","Liczba pudeł","1","50",True),n("box","Masa pudełka kg","0","20"),n("limit","Limit kg","1","5000"),
 expr("goods","items * unit"),expr("packing","boxes * box"),expr("total","goods + packing"),expr("free","limit - total"),cmp("fits","total","limit","lte"),select("status","fits","Mieści się","Za ciężka")],
 [("goods","Towar kg"),("total","Razem kg"),("free","Pozostały limit kg"),("status","Ocena")])
SEATS=goal("Miejsca na spotkanie",[
 n("rows","Rzędy","1","100",True),n("chairs","Krzesła w rzędzie","1","100",True),n("reserved","Miejsca rezerwowe","0","500",True),n("guests","Goście","1","10000",True),
 expr("all","rows * chairs"),expr("available","all - reserved"),cmp("enough","available","guests","gte"),select("status","enough","Miejsca są","Brak miejsc"),expr("difference","available - guests")],
 [("all","Wszystkie miejsca"),("available","Dostępne"),("difference","Zapas"),("status","Ocena")])
class Scripts(html.parser.HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=False);self.s=[];self.current=None
 def handle_starttag(self,tag,attrs):
  if tag=="script":self.current=[];self.s.append(self.current)
 def handle_data(self,data):
  if self.current is not None:self.current.append(data)
 def handle_endtag(self,tag):
  if tag=="script":self.current=None
def eval_node(g,inputs):
 raw,r=f.create(g,c.digest(g));p=Scripts();p.feed(raw.decode());assert len(p.s)==2
 spec=json.loads("".join(p.s[0]));runtime="".join(p.s[1]).encode()
 assert f.sha(runtime)==f.RUNTIME_SHA and ("sha256-"+base64.b64encode(bytes.fromhex(f.RUNTIME_SHA)).decode()).encode() in raw
 with tempfile.TemporaryDirectory() as tmp:
  d=pathlib.Path(tmp);(d/"runtime.js").write_bytes(runtime)
  (d/"harness.js").write_text('const f=require("./runtime.js"),q=JSON.parse(require("fs").readFileSync(0,"utf8"));try{process.stdout.write(JSON.stringify({ok:true,rows:f.evaluate(q.spec,q.inputs)}))}catch(e){process.stdout.write(JSON.stringify({ok:false,error:e.message}))}')
  out=subprocess.run(["node",str(d/"harness.js")],input=json.dumps({"spec":spec,"inputs":inputs}),cwd=d,text=True,capture_output=True,timeout=5,check=True)
  return json.loads(out.stdout)
def vals(g,inputs):r=eval_node(g,inputs);assert r["ok"],r;return [a["value"] for a in r["rows"]]
class NoModel:
 def complete(self,*arg):raise AssertionError("no model")
class T(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.t.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel());self.chat=self.state.chat;self.clock=[0.0];self.host=b.Host(os.urandom(32),lambda:self.clock[0])
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def publish(self,g):
  text="Przygotuj program";self.chat.add("user",text);a=self.host.authorize(self.chat,g,g,text);return self.host.publish(self.chat,a,g)
 def test_general_dag_unseen(self):
  self.assertEqual(vals(PACK,{"items":"8","unit":"0.25","boxes":"2","box":"0.5","limit":"3"}),["2","3","0","Mieści się"])
  self.assertEqual(vals(PACK,{"items":"3","unit":"0.1","boxes":"1","box":"0.2","limit":"1"}),["0.3","0.5","0.5","Mieści się"])
  self.assertEqual(vals(PACK,{"items":"10","unit":"2.2","boxes":"1","box":"1","limit":"20"}),["22","23","-3","Za ciężka"])
  self.assertEqual(vals(SEATS,{"rows":"5","chairs":"8","reserved":"3","guests":"35"}),["40","37","2","Miejsca są"])
  self.assertEqual(vals(SEATS,{"rows":"2","chairs":"10","reserved":"4","guests":"17"}),["20","16","-1","Brak miejsc"])
 def test_invalid_runtime_and_graph(self):
  d={"items":"8","unit":"0.25","boxes":"2","box":"0.5","limit":"3"}
  for edit in [{"items":"2.5"},{"unit":"0"},{"limit":"1e3"},{"box":"Infinity"},{"extra":"2"},{"box":"<script>"},{"boxes":"0"}]:self.assertFalse(eval_node(PACK,{**d,**edit})["ok"])
  for change in (lambda g:g.update(network="public_read"),lambda g:g["nodes"].append({"id":"x","op":"shell","command":"test"}),lambda g:g["nodes"].append(n("unused","Nieużyte")),lambda g:g["nodes"][5].update(expression="items * missing"),lambda g:g["nodes"][5].update(expression="total + 1"),lambda g:g["nodes"][5].update(expression="status + 1"),lambda g:g["nodes"][5].update(expression="fetch('x')"),lambda g:g["nodes"][0].update(label="</script>"),lambda g:g["outputs"].append({"ref":"total","label":"Powtórka"})):
   g=copy.deepcopy(PACK);change(g)
   with self.assertRaises(ValueError):f.create(g,c.digest(g))
 def test_exact_artifacts(self):
  out=here/"proof";out.mkdir(exist_ok=True)
  for name,g in [("pack",PACK),("seats",SEATS)]:
   raw,r=f.create(g,c.digest(g));alt=copy.deepcopy(g);alt["nodes"].reverse()
   self.assertEqual(f.create(alt,c.digest(alt))[0],raw);self.assertFalse(f.verify(g,c.digest(g),raw+b"x",r))
   archive,receipt=b.package(g);self.assertEqual(b.verify_archive(archive)[0],raw)
   (out/(name+".html")).write_bytes(raw);(out/(name+"-goal.json")).write_text(c.canonical(g));(out/(name+"-receipt.json")).write_text(c.canonical(r))
 def test_real_chat_preview_export(self):
  i=self.publish(PACK);html,archive,a=self.host.read(self.chat,i,True)
  self.assertEqual(self.chat.last_anchor(),a);self.assertEqual(list(self.root.iterdir()),[])
  with self.assertRaises(b.Hold):self.host.begin(self.chat,i,"preview")
  g=self.host.begin(self.chat,i,"preview",True);raw,headers=self.host.consume(self.chat,g,"preview")
  self.assertEqual(raw,html);self.assertIn("sandbox allow-scripts",headers["Content-Security-Policy"])
  with self.assertRaises(b.Hold):self.host.consume(self.chat,g,"preview")
  j=self.publish(SEATS)
  with self.assertRaises(b.Hold):self.host.begin(self.chat,i,"preview",True)
  g=self.host.begin(self.chat,i,"export_html",True);self.assertEqual(self.host.consume(self.chat,g,"export_html"),(html,"Bob-program.html","text/html"))
  with self.assertRaises(ValueError):self.chat.download_archive066(j)
 def test_stale_expiry_cancel_and_project(self):
  i=self.publish(PACK);g=self.host.begin(self.chat,i,"export_zip",True);self.clock[0]=31
  with self.assertRaises(b.Hold):self.host.consume(self.chat,g,"export_zip")
  g=self.host.begin(self.chat,i,"export_html",True);self.chat.add("user","Inny cel")
  with self.assertRaises(b.Hold):self.host.consume(self.chat,g,"export_html")
  i=self.publish(SEATS);g=self.host.begin(self.chat,i,"export_html",True);self.host.cancel()
  with self.assertRaises(b.Hold):self.host.consume(self.chat,g,"export_html")
  g=self.host.begin(self.chat,i,"export_html",True)
  with tempfile.TemporaryDirectory() as other:
   old=self.state.w.root;self.state.w.root=pathlib.Path(other)
   with self.assertRaises(b.Hold):self.host.consume(self.chat,g,"export_html")
   self.state.w.root=old
 def test_forge_and_actual_clear_replay(self):
  i=self.publish(PACK);html,archive,a=self.host.read(self.chat,i)
  forged,r=b.package(SEATS);fake={**a,"goal_sha":r["goal_sha"],"source_sha":r["source_sha"],"archive_sha":f.sha(forged),"receipt_sha":c.digest(r)}
  with self.chat.db:
   self.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(forged,i));self.chat.db.execute("UPDATE chat_anchors SET detail=? WHERE message_id=?",(c.canonical(fake),i))
  with self.assertRaises(b.Hold):self.host.read(self.chat,i)
  # Host rotation on clear, then adversarial replay of authentic old signed row same id.
  self.chat.clear();self.host.rotate()
  with self.chat.db:
   self.chat.db.execute("INSERT INTO chat_messages(id,role,content) VALUES(?,?,?)",(i,"assistant","old"))
   self.chat.db.execute("INSERT INTO chat_media(message_id,archive) VALUES(?,?)",(i,archive))
   self.chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(i,c.canonical(a)))
  with self.assertRaises(b.Hold):self.host.read(self.chat,i)
 def test_authority_and_pruning(self):
  self.chat.add("user","Zrób");a=self.host.authorize(self.chat,PACK,PACK,"Zrób")
  with self.assertRaises(b.Hold):self.host.authorize(self.chat,PACK,SEATS,"Zrób")
  self.chat.add("assistant","Inny wynik")
  with self.assertRaises(b.Hold):self.host.publish(self.chat,a,PACK)
  i=self.publish(PACK)
  for _ in range(41):self.chat.add("assistant","synthetic")
  with self.assertRaises(b.Hold):self.host.read(self.chat,i)
  self.assertIsNone(self.chat.db.execute("SELECT archive FROM chat_media WHERE message_id=?",(i,)).fetchone())
if __name__=="__main__":unittest.main(verbosity=2)
