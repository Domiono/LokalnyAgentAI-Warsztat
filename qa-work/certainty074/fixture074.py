"""Fixed fictional source provider, real loopback HTTP; reject other hosts/paths."""
import json,http.server,sys
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,urlencode
CASES=json.loads(Path(__file__).with_name('cases.json').read_text())
DDG='html.duckduckgo.com';PORT=18714
def query(c):return 'Przeszukaj internet o '+c['query']
def expected(c):return [[DDG,'/html/?'+urlencode({'q':c['query']})]]+[[urlsplit(s['url']).hostname,urlsplit(s['url']).path] for s in c['sources']]
def urls(c):return [s['url'] for s in c['sources']]
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  h=self.headers.get('Host');p=urlsplit(self.path);raw=None;kind='text/html'
  assert self.headers.get('Cookie') is None and self.headers.get('Authorization') is None
  with self.server.trace.open('a',encoding='utf-8') as f:f.write(json.dumps([h,self.path],ensure_ascii=False)+'\n')
  if h==DDG and p.path=='/html/':
   c=next((x for x in CASES if parse_qs(p.query)=={'q':[x['query']]}),None)
   if c:raw=('<html><body>'+''.join('<div class="result"><a class="result__a" href="'+s['url']+'">Dokumentacja publiczna</a></div>' for s in c['sources'])+'</body></html>').encode()
  elif not p.query:
   s=next((s for c in CASES for s in c['sources'] if h==urlsplit(s['url']).hostname and p.path==urlsplit(s['url']).path),None)
   if s:raw=('<html><head><title>Dokumentacja publiczna</title></head><body><main>'+s['body']+'</main></body></html>').encode()
  self.send_response(200 if raw is not None else 404);raw=raw or b'';self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(raw)));self.send_header('Connection','close');self.end_headers();self.wfile.write(raw)
 def do_POST(self):raise AssertionError('no public writes')
 def log_message(self,*a):pass
if __name__=='__main__':
 trace=Path(sys.argv[1]);trace.write_text('');s=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler);s.trace=trace;print('READY '+str(PORT),flush=True);s.serve_forever()
