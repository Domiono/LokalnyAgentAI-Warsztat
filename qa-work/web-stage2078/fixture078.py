"""Exact prior synthetic locked anchor and copied-claim cohorts. Local HTTP only."""
import json,http.server,html
from pathlib import Path
from urllib.parse import urlsplit,urlencode
P=Path(__file__).parent;A=json.loads((P/'anchor-locked.json').read_text());CASES=json.loads((P/'claim-locked.json').read_text())['cases'];DDG='html.duckduckgo.com'
def addr(u):return [urlsplit(u).hostname,urlsplit(u).path]
def query(q):return [DDG,'/html/?'+urlencode({'q':q})]
SEARCH={A['prior']['query']:(A['prior']['urls'],200)}
for k in ('failed','fresh'):
 SEARCH.update({q:([u],200) for q,u in zip(A[k]['queries'],A[k]['urls'])})
PAGES={u:b for k in ('prior','failed','fresh') for u,b in zip(A[k]['urls'],A[k]['body'])}
FAIL=A['prior']['urls'][1]
ANCHOR_TRACE=[query(A['prior']['query']),*map(addr,A['prior']['urls']),addr(FAIL)]
for k in ('failed','fresh'):
 for q,u in zip(A[k]['queries'],A[k]['urls']):ANCHOR_TRACE.extend([query(q),addr(u)])
CLAIM_TRACE=[]
for c in CASES:
 SEARCH[c['input_claim']]=([c['urls'][i] for i in c['first']],200)
 first=[query(c['input_claim'])]+[addr(c['urls'][i]) for i in c['first']]
 c['trace']=first.copy()
 if c['id'] not in ('conflict-present','unknown-provider-scope'):
  SEARCH[c['q2']]=([c['urls'][i] for i in c['second']],c.get('second_status',200))
  c['trace']+=[query(c['q2'])]+[addr(c['urls'][i]) for i in c['second'] if i not in c['first']]
 CLAIM_TRACE+=c['trace']
 for i,u in enumerate(c['urls']):PAGES[u]=c['negative'] if i==2 else c['claim']+'.'
EXPECTED=ANCHOR_TRACE+CLAIM_TRACE
assert len(ANCHOR_TRACE)==12 and len(CLAIM_TRACE)==19
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  h=self.headers.get('Host');u='https://'+str(h)+self.path;item=[h,self.path]
  assert all(self.headers.get(k) is None for k in ('Cookie','Authorization','Referer'))
  with self.server.trace.open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps(item,ensure_ascii=False)+'\n')
  rows=[json.loads(x) for x in self.server.trace.read_text(encoding='utf-8').splitlines()]
  assert rows==EXPECTED[:len(rows)],'unexpected exact request order'
  raw=None;code=200
  for q,(urls,status) in SEARCH.items():
   if item==query(q):raw='<html><body>'+''.join('<div class="result"><a class="result__a" href="'+x+'">Dokumentacja publiczna</a></div>' for x in urls)+'</body></html>';code=status
  if u in PAGES and not(u==FAIL and rows.count(item)>1):
   raw='<html><body><main><p>'+html.escape(PAGES[u])+'</p><p hidden>UNVERIFIED 9999 HIDDEN-DECOY-077 provider = arbitrary</p></main></body></html>'
  if raw is None:assert u==FAIL;code=404;raw=''
  b=raw.encode();self.send_response(code);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(b)));self.send_header('Connection','close');self.end_headers();self.wfile.write(b)
 def do_POST(self):raise AssertionError('no external writes')
