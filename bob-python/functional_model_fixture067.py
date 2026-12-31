"""Synthetic localhost protocol test, not a model-quality claim."""
import http.server,json,threading
from contextlib import contextmanager
import functional_model067 as m
KEY="synthetic-functional-qa";PORT=18084
RUN="Przetestuj model na prawdziwych zadaniach"
SHOW="Porownaj funkcjonalne testy modelu"
GOOD=["(x+y)/2","x-x*y/100","60*x+y","max(x-y,0)","14","lodówka","NIE","6"]+[json.dumps(c["expected"],ensure_ascii=False) for c in m.CASES[8:]]
MIXED=["x+y","x","60*x+y","```x-y```","14","szafa","NIE","Sześć elementów",GOOD[8],'{"value":0,"source":"S1"}',"S2",GOOD[11]]
@contextmanager
def fixture():
    sequence=MIXED+GOOD+[GOOD[0],None];seen=[];errors=[]
    class Server(http.server.BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_GET(self):
            if self.path!="/health" or self.headers.get("Authorization")!="Bearer "+KEY:errors.append("unexpected health");self.send_error(403);return
            self.send_response(200);self.end_headers()
        def do_POST(self):
            try:
                assert self.path=="/v1/chat/completions" and self.headers.get("Authorization")=="Bearer "+KEY
                body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                i=len(seen);assert i<len(sequence)
                assert body==m.payload(m.CASES[i%12]),body
                seen.append(body)
                if sequence[i] is None:self.send_error(503);return
                data=json.dumps({"choices":[{"message":{"content":sequence[i]}}]}).encode()
                self.send_response(200);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
            except Exception as e:errors.append(str(e));self.send_error(500)
    server=http.server.ThreadingHTTPServer(("127.0.0.1",PORT),Server);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield seen,errors
    finally:server.shutdown();server.server_close();thread.join(timeout=3)
