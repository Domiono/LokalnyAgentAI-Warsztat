"""Loopback-only locked fictional research transport; exact payloads, no live request."""
import json,http.server,sys,html
from pathlib import Path
from urllib.parse import urlsplit,urlencode
C=json.loads(Path(__file__).with_name('locked.json').read_text())
DDG='html.duckduckgo.com';PORT=18714
SEARCH={C['prior']['query']:C['prior']['urls']}
for k in ('failed','fresh'):
 SEARCH.update({q:[u] for q,u in zip(C[k]['queries'],C[k]['urls'])})
PAGES={u:b for k in ('prior','failed','fresh') for u,b in zip(C[k]['urls'],C[k]['body'])}
FAIL=C['prior']['urls'][1]
def addr(u):return [urlsplit(u).hostname,urlsplit(u).path]
def query(q):return [DDG,'/html/?'+urlencode({'q':q})]
EXPECTED=[query(C['prior']['query']),*map(addr,C['prior']['urls']),addr(FAIL)]
for k in ('failed','fresh'):
 for q,u in zip(C[k]['queries'],C[k]['urls']):EXPECTED.extend([query(q),addr(u)])
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  h=self.headers.get('Host');u='https://'+str(h)+self.path;pair=[h,self.path]
  assert all(self.headers.get(k) is None for k in ('Cookie','Authorization','Referer'))
  with self.server.trace.open('a',encoding='utf-8') as f:f.write(json.dumps(pair,ensure_ascii=False)+'\n')
  rows=[json.loads(x) for x in self.server.trace.read_text().splitlines()]
  assert rows==EXPECTED[:len(rows)],'unexpected exact request order'
  raw=None
  for q,urls in SEARCH.items():
   if pair==query(q):raw='<html><body>'+''.join('<div class="result"><a class="result__a" href="'+x+'">Dokumentacja publiczna</a></div>' for x in urls)+'</body></html>'
  if u in PAGES and not(u==FAIL and rows.count(pair)>1):
   raw='<html><body><main><p>'+html.escape(PAGES[u])+'</p><p hidden>HIDDEN-DECOY-077</p></main></body></html>'
  if raw is None:assert u==FAIL
  b=(raw or '').encode();self.send_response(200 if raw is not None else 404);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(b)));self.send_header('Connection','close');self.end_headers();self.wfile.write(b)
 def do_POST(self):raise AssertionError('no public writes')
if __name__=='__main__':
 trace=Path(sys.argv[1]);trace.write_text('');s=http.server.HTTPServer(('127.0.0.1',PORT),Handler);s.trace=trace;print('READY '+str(PORT),flush=True);s.serve_forever()
