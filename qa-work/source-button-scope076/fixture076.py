"""One fixed synthetic direct two-source comparison, no discovery provider."""
import http.server,sys,json
from pathlib import Path
URLS=["https://cedar-wiki.example.org/reference","https://flint-manual.example.com/reference"]
TEXT=["Czujnik termiczny pobiera próbki co 12 sekund w trybie standardowym.","Czujnik termiczny pobiera próbki co 15 sekund w trybie standardowym."]
QUERY="Porownaj strony "+URLS[0]+" i "+URLS[1]+" pod katem czujnik termiczny"
FOLLOW="Czy zrodla S1 i S2 mowia to samo?"
CANONICAL="Porównaj wiarygodność źródeł S1 i S2."
FRESH="Otwórz "+URLS[0]
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  u="https://"+self.headers.get("Host","")+self.path
  with self.server.trace.open("a",encoding="utf-8") as f:f.write(json.dumps(u)+"\n")
  if u not in URLS:
   self.send_error(404);return
  raw=("<html><body><main><p>"+TEXT[URLS.index(u)]+"</p></main></body></html>").encode()
  self.send_response(200);self.send_header("Content-Type","text/html");self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
if __name__=="__main__":
 s=http.server.ThreadingHTTPServer(("127.0.0.1",18720),Handler);s.trace=Path(sys.argv[1]);s.trace.write_text("",encoding="utf-8");print("READY 18720",flush=True);s.serve_forever()
