"""Actual local stream cancellation on an installed synthetic file; no model weights."""
import ast, hashlib, json, os, socket, sqlite3, subprocess, sys, tempfile, time, unittest, urllib.request
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from model_profiles import PROFILES,ModelProfile
import model_stop059

class PrepareCancel(unittest.TestCase):
 def test_hash_cancel_preserves_original_child_exact_profile_and_next_task(self):
  with tempfile.TemporaryDirectory() as d,patch.dict(os.environ):
   root=Path(d);exe=root/"engine";exe.touch()
   chat=root/PROFILES["bielik15"].filename;chat.write_bytes(b"chat")
   coder=root/PROFILES["3"].filename
   chunk=b"q"*(1024*1024);size=64*len(chunk); h=hashlib.sha256()
   with coder.open("wb") as file:
    for _ in range(64):file.write(chunk);h.update(chunk)
   p=PROFILES["3"];children=[]
   def spawn(cmd,**kwargs):
    self.assertTrue(all(c.poll() is not None for c in children))
    child=subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"],**kwargs);children.append(child);return child
   with patch.dict(PROFILES,{"3":ModelProfile(p.label,p.filename,p.url,size,h.hexdigest())}):
    m=ManagedEngine(exe,chat,ram=lambda:5*1024**3,spawn=spawn,health=lambda p,k:True,client=lambda p:object(),logdir=root)
    try:
     m.ensure();original=m.proc;events=[];checks=0
     def disconnected():
      nonlocal checks
      checks+=1
      return checks>=5
     t=time.monotonic()
     with model_stop059.observe(events.append,disconnected):
      with self.assertRaisesRegex(model_stop059.Cancelled,"Nie uruchomiłem zadania"):
       with m.coding():self.fail("coding started")
     elapsed=time.monotonic()-t
     self.assertEqual(len(children),1);self.assertIs(m.proc,original);self.assertIsNone(original.poll())
     self.assertTrue(m.preferred.samefile(chat));self.assertTrue(m.active.samefile(chat))
     self.assertEqual(events[0]["model_active"],True);self.assertEqual(events[-1]["model_active"],False)
     self.assertEqual(hashlib.sha256(coder.read_bytes()).hexdigest(),h.hexdigest())
     with m.coding(): self.assertTrue(m.active.samefile(coder))
     self.assertIsNone(m.proc);self.assertEqual(os.environ["LOCAL_AGENT_MODEL_MODE"],"bielik_chat_preview")
     m.ensure();self.assertTrue(m.active.samefile(chat))
     print(f"Actual 64MiB verification interrupted in {elapsed:.3f}s; no coder child, next exact-hash job and profile recover")
    finally:m.stop()
    self.assertTrue(all(c.poll() is not None for c in children))

 def test_actual_ndjson_abort_then_exact_next_task(self):
  root=Path(__file__).resolve().parents[1]
  tree=ast.parse((root/"browser_coder_prepare_cancel067.py").read_text())
  server=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="SERVER" for t in n.targets))
  with tempfile.TemporaryDirectory() as d:
   env={**os.environ,"HOME":d,"USERPROFILE":d,"BOB_QA_ROOT":d}
   proc=subprocess.Popen([sys.executable,"-c",server],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   try:
    url=proc.stdout.readline().strip().split("adres: ",1)[1]
    base,token=url.split("/#",1);port=int(base.rsplit(":",1)[1])
    def post(path,data):
     req=urllib.request.Request(base+"/api/"+path,data=json.dumps(data).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
     with urllib.request.urlopen(req,timeout=60) as response:return response.read().decode()
    def stream(text):
     rows=[json.loads(line) for line in post("chat_stream",{"text":text}).splitlines()]
     self.assertFalse(any("error" in row for row in rows),rows)
     return next(row["result"] for row in rows if "result" in row)
    self.assertIn("QA gotowa odpowiedź",stream("Napisz opis: Pierwszy tekst testowy.")["answer"])
    task="Zmien plik example.py: funkcja label ma zwracac nazwe malymi literami. Zachowaj nazwe funkcji."
    body=json.dumps({"text":task}).encode()
    with socket.create_connection(("127.0.0.1",port),timeout=10) as sock:
     head=f"POST /api/chat_stream HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nContent-Type: application/json\r\nX-Agent-Token: {token}\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
     sock.sendall(head+body)
     data=b""
     while b'"coder_preparing067": true' not in data:
      block=sock.recv(4096);self.assertTrue(block,data);data+=block
     limit=time.monotonic()+10
     trace=Path(d)/"trace.jsonl"
     while "hash_started" not in trace.read_text() and time.monotonic()<limit:time.sleep(.03)
     self.assertIn("hash_started",trace.read_text())
     stopped=time.monotonic();sock.shutdown(socket.SHUT_RDWR)
    snapshot=json.loads(post("chat_history",{}))
    self.assertIn("Nie uruchomiłem zadania",snapshot["history"][-1]["content"])
    self.assertLess(time.monotonic()-stopped,3)
    with closing(sqlite3.connect(str(Path(d)/"memory.sqlite"))) as db:
     detail=db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0]
     self.assertEqual(json.loads(detail)["kind"],"interrupted_generation")
    entries=[json.loads(line) for line in trace.read_text().splitlines()]
    self.assertEqual([e["start"] for e in entries if "start" in e],["bielik-15b-chat.gguf"])
    self.assertFalse(any("edit" in e for e in entries))
    self.assertIn("Przygotowałem poprawkę",stream(task)["answer"])
    self.assertIn("QA gotowa odpowiedź",stream("Napisz opis: Drugi tekst testowy.")["answer"])
    post("close",{})
    out,err=proc.communicate(timeout=20);self.assertEqual(proc.returncode,0,err);self.assertIn("SOURCE_UNCHANGED",out)
    print("Actual loopback NDJSON abort inside verification stopped before code inference; durable marker, next exact-hash proposal and original profile recovered")
   finally:
    if proc.poll() is None:proc.terminate();proc.communicate(timeout=10)

if __name__=="__main__":unittest.main()
