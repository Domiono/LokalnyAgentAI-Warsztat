"""QA-only synthetic local model transport; never a model-quality claim."""
import http.server,json,threading
from contextlib import contextmanager
import intent_benchmark066 as m
KEY="synthetic-intent-qa";PORT=18083
RUN="Przetestuj dobor narzedzi modelu"
SHOW="Porownaj testy doboru narzedzi"
AUDIT="Ocen typ zadania: Pokaz wiersze 4-8 w pliku Physics.gd"
HOLD="Ocen typ zadania: Jaki rozmiar ma model.glb?"
@contextmanager
def fixture():
    sequence=["F"]*18+[e for _,e in m.CASES]+["A",None];seen=[];errors=[]
    class Server(http.server.BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_GET(self):
            if self.path!="/health" or self.headers.get("Authorization")!="Bearer "+KEY:
                errors.append("Unexpected health/auth");self.send_error(403);return
            self.send_response(200);self.end_headers()
        def do_POST(self):
            try:
                assert self.path=="/v1/chat/completions" and self.headers.get("Authorization")=="Bearer "+KEY
                body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                i=len(seen);assert i<len(sequence)
                assert body==m.payload(m.CASES[i%18][0]),body
                seen.append(body)
                if sequence[i] is None:self.send_error(503);return
                data=json.dumps({"choices":[{"message":{"content":sequence[i]}}]}).encode()
                self.send_response(200);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
            except Exception as e:errors.append(str(e));self.send_error(500)
    server=http.server.ThreadingHTTPServer(("127.0.0.1",PORT),Server)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield seen,errors
    finally:server.shutdown();server.server_close();thread.join(timeout=3)
