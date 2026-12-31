"""QA-only synthetic local model boundary; never measures real model quality."""
import http.server
import json
import threading
from contextlib import contextmanager
import model_evaluation065 as m
KEY="synthetic-local-qa"
PORT=18082
RUN="Przetestuj model rozmowy"
SHOW="Porownaj ostatnie testy modelu"

@contextmanager
def fixture():
    sequence=["B","A","A","B.","Błąd","C"]+[c[2] for c in m.CASES]+["B",None]
    seen=[]
    errors=[]
    class Server(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path!="/health" or self.headers.get("Authorization")!="Bearer "+KEY:
                errors.append("Unexpected health/auth");self.send_error(403);return
            self.send_response(200);self.end_headers()
        def do_POST(self):
            try:
                assert self.path=="/v1/chat/completions" and self.headers.get("Authorization")=="Bearer "+KEY
                body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                i=len(seen)
                assert i<len(sequence)
                assert body==m.payload(m.CASES[i%6][1]),body
                seen.append(body)
                if sequence[i] is None:self.send_error(503);return
                data=json.dumps({"choices":[{"message":{"content":sequence[i]}}]}).encode()
                self.send_response(200);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
            except Exception as e:
                errors.append(str(e));self.send_error(500)
    server=http.server.ThreadingHTTPServer(("127.0.0.1",PORT),Server)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        yield seen,errors
    finally:
        server.shutdown();server.server_close();thread.join(timeout=3)
