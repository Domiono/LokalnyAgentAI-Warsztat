import http.server
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from agent import LocalModel,Memory,Workspace
from gui import State
import model_evaluation065 as m

class Fixture(http.server.BaseHTTPRequestHandler):
    replies=[]
    requests=[]
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path!="/health":self.send_error(404);return
        self.send_response(200);self.end_headers()
    def do_POST(self):
        if self.path!="/v1/chat/completions":self.send_error(404);return
        body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.requests.append(body)
        if not self.replies:
            self.send_error(503);return
        reply=self.replies.pop(0)
        data=json.dumps({"choices":[{"message":{"content":reply}}]}).encode()
        self.send_response(200);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)

class Evaluation(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        home=patch.object(Path,"home",return_value=Path(d.name));home.start();self.addCleanup(home.stop)
        self.w=Workspace(d.name);self.mem=Memory(":memory:");self.addCleanup(self.mem.db.close)
        Fixture.replies=[];Fixture.requests=[]
        self.server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Fixture)
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        model=LocalModel(self.server.server_port)
        self.state=State(self.w,self.mem,model)
        self.send=lambda message:self.state.chat.send(message)["answer"]
    def test_synthetic_chat_actual_loopback_scores_comparison(self):
        self.send("Zapamiętaj że mój ulubiony kolor to FIKCYJNY-STARY-WPIS")
        self.assertIn("Nie ma ukończonego",self.send("Pokaz wyniki testow modelu"))
        Fixture.replies.extend(["B","A","A","B.","Błąd","C"])
        r=self.send("Przetestuj model rozmowy")
        self.assertIn("Poprawne 4/6; błędne 1, niepoprawny format 1",r)
        self.assertEqual(len(Fixture.requests),6)
        for i,b in enumerate(Fixture.requests):
            self.assertEqual(b,m.payload(m.CASES[i][1]))
            self.assertNotIn("FIKCYJNY-STARY",json.dumps(b))
            self.assertNotIn("tools",b)
        Fixture.replies.extend(x[2] for x in m.CASES)
        self.assertIn("Poprawne 6/6",self.send("Przetestuj model rozmowy"))
        self.state=State(self.w,self.mem,self.state.agent.model)
        report=self.send("Porownaj ostatnie testy modelu")
        self.assertIn("Poprawne 6/6",report);self.assertIn("Poprawne 4/6",report)
    def test_incomplete_preserves_previous(self):
        Fixture.replies.extend(x[2] for x in m.CASES)
        self.send("Przetestuj model rozmowy")
        raw=self.mem.db.execute("SELECT value FROM chat_options WHERE name=?",(m.KEY,)).fetchone()[0]
        Fixture.replies.append("B")
        self.assertEqual(self.send("Przetestuj model rozmowy"),m.BAD)
        self.assertEqual(self.mem.db.execute("SELECT value FROM chat_options WHERE name=?",(m.KEY,)).fetchone()[0],raw)
    def test_unavailable_never_starts(self):
        self.state.agent.model=object()
        self.assertEqual(self.send("Przetestuj model rozmowy"),m.NO_MODEL)
        self.assertFalse(Fixture.requests)
    def test_nonloopback_refused(self):
        for url in ("https://127.0.0.1:8080/v1/chat/completions","http://example.org:8080/v1/chat/completions",
                    "http://127.0.0.1:8080/health","http://127.0.0.1:8080/v1/chat/completions?x=1"):
            with self.assertRaises(ValueError):m.local_sender(url,None)
    def test_strict_storage_and_neutral_route(self):
        for raw in ('[["unknown",["ok"],1]]','[["model lokalny (nazwa niepotwierdzona)",["ok"],3]]','{}'):
            with self.assertRaises(ValueError):m.load(raw)
        self.assertIsNone(m.request("Czy ten model w ogóle działa?"))
        self.assertIsNone(m.request("Nie przetestuj model rozmowy"))
