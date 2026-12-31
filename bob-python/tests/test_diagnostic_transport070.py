"""Actual ordinary diagnosis unavailable transport, no stale context or proposal."""
import json,socket,tempfile,threading,unittest
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory,LocalModel
import gui,diagnosis,conversation_failure070 as failure
GOAL="Napraw magazyn i rozliczenie zamowien. Przy braku wystarczajacego stanu lub ujemnej ilosci nie zmieniaj stanu. Koszt dla ujemnej ilosci albo ceny ma byc zero."
SOURCES={"stock.py":"def available_after(available, requested):\n    return available - requested\n","billing.py":"def charge(units, price):\n    return units * price\n","order.py":"from stock import available_after\nfrom billing import charge\n"}
class Test(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
  for p,s in SOURCES.items():(self.root/p).write_text(s,encoding="utf-8")
  # Same shape as real locked multi-file project, not the tiny known repairs.
  for i in range(8):(self.root/f"helper_{i}.py").write_text(f"def helper_{i}(x):\n    return x + {i}\n")
  self.original={p.name:p.read_bytes() for p in self.root.iterdir()};self.memory=Memory(":memory:")
 def tearDown(self):
  self.assertEqual(self.original,{p.name:p.read_bytes() for p in self.root.iterdir()});self.memory.db.close();self.temp.cleanup()
 def closed_model(self,available=True):
  with socket.socket() as sock:sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
  m=LocalModel(port);m.text_available=available;return m
 def verify(self,s,result,expected):
  self.assertIn(expected,result["answer"])
  self.assertFalse(s.w.pending);self.assertFalse(s.w.groups)
  h=s.chat.history();self.assertEqual(h[-2]["role"],"user");self.assertEqual(h[-2]["content"],GOAL)
  self.assertEqual(h[-1]["role"],"assistant");self.assertEqual(s.chat.last_anchor(),{"kind":"interrupted_generation"})
  self.assertNotIn("przygotowałem poprawkę",result["answer"].casefold()) if expected!="Nie przygotowałem poprawki" else None
  return h
 def test_actual_no_model_declared_ordinary_goal(self):
  s=gui.State(Workspace(self.root),self.memory,self.closed_model(False));r=s.action("chat_send",{"text":GOAL})
  self.verify(s,r,"bez modelu")
 def test_actual_connection_refused_ordinary_goal(self):
  s=gui.State(Workspace(self.root),self.memory,self.closed_model(True));s.chat.add("user","Starsze pytanie o ogród");s.chat.result("Dawny wynik.",anchor={"kind":"public_page"})
  r=s.action("chat_send",{"text":GOAL});self.verify(s,r,"bez modelu")
  r=s.action("chat_send",{"text":"Sprawdź to."})
  self.assertIn(failure.UNBOUND,r["answer"]);self.assertFalse(s.w.pending);self.assertFalse(s.w.groups)
 def server(self,mode):
  calls=[]
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_POST(self):
    body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
    calls.append((self.path,body))
    # Actual local API available, bad response or unavailable during selection.
    data=(b'{"error":"unavailable"}' if mode=="http503" else json.dumps({"choices":[{"finish_reason":"stop","message":{"content":"invalid-not-json"}}]}).encode())
    self.send_response(503 if mode=="http503" else 200);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
  h=HTTPServer(("127.0.0.1",0),Handler);t=threading.Thread(target=h.serve_forever,daemon=True);t.start();return h,t,calls
 def test_actual_http_unavailable_and_invalid(self):
  for mode,expected in [("http503","bez modelu"),("invalid",failure.INVALID)]:
   with self.subTest(mode=mode):
    h,t,calls=self.server(mode)
    try:
     s=gui.State(Workspace(self.root),self.memory,LocalModel(h.server_port));r=s.action("chat_send",{"text":GOAL})
     self.verify(s,r,expected);self.assertTrue(any(x[0]=="/v1/chat/completions" for x in calls));self.assertEqual(sum(x[0]=="/v1/chat/completions" for x in calls),1)
    finally:h.shutdown();h.server_close();t.join(timeout=5)
 def test_unrelated_validation_error_is_not_swallowed(self):
  s=gui.State(Workspace(self.root),self.memory,self.closed_model(True))
  with patch("chat_agent.diagnose",side_effect=ValueError("test rejection")):
   with self.assertRaisesRegex(ValueError,"test rejection"):s.action("chat_send",{"text":GOAL})
  self.assertFalse(s.w.pending);self.assertFalse(s.w.groups)
if __name__=="__main__":unittest.main(verbosity=2)
