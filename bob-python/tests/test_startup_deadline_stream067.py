"""Actual GUI NDJSON endpoint: failed startup stays visible, not in next model context."""
import ast,os,sys,json,tempfile,subprocess,unittest,urllib.request,sqlite3
from contextlib import closing
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DeadlineStream(unittest.TestCase):
 def test_actual_stream_marks_stopped_turn_and_recovers(self):
  src=ast.parse((ROOT/"browser_startup_deadline067.py").read_text())
  server=next(ast.literal_eval(n.value) for n in src.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="SERVER" for t in n.targets))
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
   p=subprocess.Popen([sys.executable,"-c",server],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   try:
    url=p.stdout.readline().strip().split("adres: ",1)[1]
    base,token=url.split("/#",1)
    def post(path,data):
     req=urllib.request.Request(base+"/api/"+path,data=json.dumps(data).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
     with urllib.request.urlopen(req,timeout=20) as response:return response.read().decode()
    def stream(text):
     rows=[json.loads(line) for line in post("chat_stream",{"text":text}).splitlines()]
     self.assertFalse(any("error" in row for row in rows),rows)
     return next(row["result"] for row in rows if "result" in row)
    first=stream("Napisz opis: Pierwszy tekst testowy.")
    self.assertIn("nie potwierdził gotowości w wyznaczonym czasie",first["answer"])
    with closing(sqlite3.connect(str(d/"memory.sqlite"))) as db:
     detail=db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0]
     self.assertEqual(json.loads(detail)["kind"],"interrupted_generation")
    second=stream("Napisz opis: Drugi tekst testowy.")
    self.assertIn("QA gotowa odpowiedź",second["answer"])
    self.assertEqual(len(second["history"]),4)
    post("close",{})
    out,err=p.communicate(timeout=20)
    self.assertEqual(p.returncode,0,err);self.assertIn("ACTUAL_HEALTH_REQUESTS",out)
    print("PASS actual GUI NDJSON stream: visible interrupted startup anchor; next real health child received no failed prior prompt")
   finally:
    if p.poll() is None:p.terminate();p.wait(timeout=10)
if __name__=="__main__":unittest.main()
