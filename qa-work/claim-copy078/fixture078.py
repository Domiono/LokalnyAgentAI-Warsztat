"""Actual synthetic locked search and page responses. No external transport."""
import json,http.server,sys,html
from pathlib import Path
from urllib.parse import urlsplit,urlencode
CASES=json.loads(Path(__file__).with_name('locked-native.json').read_text())['cases'];PORT=18714;DDG='html.duckduckgo.com'
def query(q):return [DDG,'/html/?'+urlencode({'q':q})]
def addr(u):return [urlsplit(u).hostname,urlsplit(u).path]
EXPECTED=[];SEARCH={};PAGES={}
for c in CASES:
 SEARCH[c['input_claim']]=(c,c['first'],200)
 first=[query(c['input_claim'])]+[addr(c['urls'][i]) for i in c['first']]
 EXPECTED+=first;c['trace']=first.copy()
 if c['id'] not in ('conflict-present','unknown-provider-scope'):
  SEARCH[c['q2']]=(c,c['second'],c.get('second_status',200))
  more=[query(c['q2'])]+[addr(c['urls'][i]) for i in c['second'] if i not in c['first']]
  EXPECTED+=more;c['trace']+=more
 for i,u in enumerate(c['urls']):PAGES[u]=c['negative'] if i==2 else c['claim']+'.'
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  h=self.headers.get('Host');u='https://'+str(h)+self.path;item=[h,self.path]
  assert all(self.headers.get(k) is None for k in ('Cookie','Authorization','Referer'))
  with self.server.trace.open('a',encoding='utf-8') as f:f.write(json.dumps(item,ensure_ascii=False)+'\n')
  rows=[json.loads(x) for x in self.server.trace.read_text().splitlines()]
  assert rows==EXPECTED[:len(rows)],'unexpected exact request'
  raw=None;code=200
  for q,(c,indices,status) in SEARCH.items():
   if item==query(q):raw='<html><body>'+''.join('<div class="result"><a class="result__a" href="'+c['urls'][i]+'">Dokumentacja publiczna</a></div>' for i in indices)+'</body></html>';code=status
  if u in PAGES:raw='<html><body><main><p>'+html.escape(PAGES[u])+'</p><p hidden>UNVERIFIED 9999 provider = arbitrary</p></main></body></html>'
  assert raw is not None
  b=raw.encode();self.send_response(code);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(b)));self.send_header('Connection','close');self.end_headers();self.wfile.write(b)
 def do_POST(self):raise AssertionError
if __name__=='__main__':
 trace=Path(sys.argv[1]);trace.write_text('');s=http.server.HTTPServer(('127.0.0.1',PORT),Handler);s.trace=trace;print('READY '+str(PORT),flush=True);s.serve_forever()
