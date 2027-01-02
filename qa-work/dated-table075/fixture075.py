"""Exact sequential fictional source GETs, real loopback transport only."""
import json,http.server,sys,html
from pathlib import Path
from urllib.parse import urlsplit,urlencode
CASES=json.loads(Path(__file__).with_name("cases.json").read_text())
DDG="html.duckduckgo.com";HOSTS=("table-a.example.org","table-b.example.com");PORT=18714
def query(c):return "Przeszukaj internet o "+c["query"]
def urls(c):return ["https://"+h+"/"+c["id"] for h in HOSTS]
def expected(c):return [[DDG,"/html/?"+urlencode({"q":c["query"]})]]+[[h,"/"+c["id"]] for h in HOSTS]
TRACE=[x for c in CASES for x in expected(c)]
def document(c,i):
 tables=c["left" if i==0 else "right"];out=[]
 for rows in tables:
  out.append("<table>")
  for j,row in enumerate(rows):
   tag="th" if j==0 else "td";attrs=' scope="col"' if j==0 else ""
   out.append("<tr>"+"".join("<"+tag+attrs+">"+html.escape(v)+"</"+tag+">" for v in row)+"</tr>")
  out.append("</table>")
 return ("<!doctype html><html><head><title>Katalog publiczny</title></head><body><main>"+"".join(out)+"</main></body></html>").encode()
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  h=self.headers.get("Host");assert not self.headers.get("Cookie") and not self.headers.get("Authorization")
  trace=self.server.trace;seen=[json.loads(x) for x in trace.read_text().splitlines()];k=len(seen)
  with trace.open("a",encoding="utf-8") as f:f.write(json.dumps([h,self.path])+"\n")
  raw=None
  if k<len(TRACE) and [h,self.path]==TRACE[k]:
   c=CASES[k//3];slot=k%3
   if slot==0:raw=("<html><body>"+"".join('<div class="result"><a class="result__a" href="'+u+'">Katalog publiczny</a></div>' for u in urls(c))+"</body></html>").encode()
   else:raw=document(c,slot-1)
  self.send_response(200 if raw is not None else 404);raw=raw or b"";self.send_header("Content-Type","text/html");self.send_header("Content-Length",str(len(raw)));self.send_header("Connection","close");self.end_headers();self.wfile.write(raw)
 def do_POST(self):raise AssertionError("no public writes")
 def log_message(self,*a):pass
if __name__=="__main__":
 trace=Path(sys.argv[1]);trace.write_text("");s=http.server.ThreadingHTTPServer(("127.0.0.1",PORT),Handler);s.trace=trace;print("READY "+str(PORT),flush=True);s.serve_forever()
