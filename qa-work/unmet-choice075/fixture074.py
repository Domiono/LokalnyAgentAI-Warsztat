"""Neutral fixed public-shaped synthetic loopback, record all requests."""
import json,http.server,sys
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,urlencode
C=json.loads(Path(__file__).with_name('cases.json').read_text(encoding='utf-8'));DDG='html.duckduckgo.com';PORT=18714
QUERIES=[C['query'],C['other_query'],C['forbidden_query']];U=urlsplit(C['url'])
def expected(k):
 return [U.hostname,U.path] if k=='page' else [DDG,'/html/?'+urlencode({'q':C[k]})]
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  h=self.headers.get('Host');p=urlsplit(self.path);raw=None
  assert self.headers.get('Cookie') is None and self.headers.get('Authorization') is None
  with self.server.trace.open('a',encoding='utf-8') as f:f.write(json.dumps([h,self.path],ensure_ascii=False)+'\n')
  if h==DDG and p.path=='/html/' and len(parse_qs(p.query).get('q',[]))==1 and parse_qs(p.query)['q'][0] in QUERIES:
   raw=('<html><body><div class="result"><a class="result__a" href="'+C['url']+'">Dokumentacja próbki</a></div></body></html>').encode()
  elif h==U.hostname and p.path==U.path and not p.query:raw=('<html><head><title>Dokumentacja próbki</title></head><body><main><p>'+C['quote']+'</p></main></body></html>').encode()
  self.send_response(200 if raw else 404);raw=raw or b'';self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(raw)));self.send_header('Connection','close');self.end_headers();self.wfile.write(raw)
 def do_POST(self):raise AssertionError('no public writes')
 def log_message(self,*a):pass
if __name__=='__main__':
 trace=Path(sys.argv[1]);trace.write_text('');s=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler);s.trace=trace;print('READY '+str(PORT),flush=True);s.serve_forever()
