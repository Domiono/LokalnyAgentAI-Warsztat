"""Fixed public synthetic corpus served ONLY on localhost; unexpected host, query or path rejected."""
from pathlib import Path
import http.server, json,sys,html
from urllib.parse import urlsplit,parse_qs,urlencode
CASES=json.loads(Path(__file__).with_name('cases.json').read_text())
PORT=18714
DDG='html.duckduckgo.com'
WEB='details-fixture.example.org'
def url(c):return 'https://'+WEB+'/'+c['id']
def query(c):return 'Przeszukaj internet o '+c['query']
def document(c):return ('<!doctype html><html><head><title>Dokumentacja publiczna</title></head><body><main>'+c['body']+'</main></body></html>').encode()
def expected(c):return [[DDG,'/html/?'+urlencode({'q':c['query']})],[WEB,'/'+c['id']]]
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  h=self.headers.get('Host');p=urlsplit(self.path);raw=None;kind='text/html'
  assert self.headers.get('Cookie') is None and self.headers.get('Authorization') is None
  with self.server.trace.open('a',encoding='utf-8') as f:f.write(json.dumps([h,self.path],ensure_ascii=False)+'\n')
  if h==DDG and p.path=='/html/':
   c=next((x for x in CASES if parse_qs(p.query)=={'q':[x['query']]}),None)
   if c:raw=('<html><body><a class="result__a" href="'+url(c)+'">Dokumentacja publiczna</a></body></html>').encode()
  elif h==WEB and not p.query:
   c=next((x for x in CASES if p.path=='/'+x['id']),None)
   if c:raw=document(c)
  self.send_response(200 if raw is not None else 404);raw=raw or b'';self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(raw)));self.send_header('Connection','close');self.end_headers();self.wfile.write(raw)
 def do_POST(self):raise AssertionError('no public writes')
 def log_message(self,*a):pass
if __name__=='__main__':
 trace=Path(sys.argv[1]);trace.write_text('');s=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler);s.trace=trace;print('READY '+str(PORT),flush=True);s.serve_forever()
