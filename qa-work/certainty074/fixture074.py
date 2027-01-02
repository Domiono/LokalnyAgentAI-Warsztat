"""Fixed fictional source provider, real loopback HTTP; reject other hosts/paths."""
import json,http.server,sys
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,urlencode
CASES=json.loads(Path(__file__).with_name('cases.json').read_text())
DDG='html.duckduckgo.com';PORT=18714
def query(c):return 'Przeszukaj internet o '+c['query']
def expected(c):return [[DDG,'/html/?'+urlencode({'q':c['query']})]]+[[urlsplit(s['url']).hostname,urlsplit(s['url']).path] for s in c['sources']]
def urls(c):return [s['url'] for s in c['sources']]
def assert_goal(c,a,answer):
 # Only the independently reviewed 17 vs 21 cm conflict changes status.
 # All source/quote/transport assertions in callers remain unchanged.
 import hashlib
 def digest(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()
 assert a['sources']==urls(c)
 step=a['goal_public068']['last_step'];e=step['evidence'];comparison=e['comparison'];ids=list(range(1,len(c['sources'])+1))
 assert step['id']=='public1' and e['full_sources']==comparison['full_sources']==ids
 assert [x['source'] for x in e['actual_reads']]==ids and [x['url'] for x in e['actual_reads']]==urls(c)
 for i,(read,proof,source) in enumerate(zip(e['actual_reads'],comparison['proof'],c['sources']),1):
  assert type(read['capture_ms']) is int and read['capture_ms']>0
  assert read['body_digest']==proof['body_digest']==digest([source['quote']]) and proof['source']==i and proof['matched']==1
 assert len(comparison['proof'])==len(ids)
 if c['id']=='conflict':
  assert ids==[1,2] and step['status']=='inconclusive' and comparison['state']=='conflicting'
  assert comparison['comparison']=={'sources':[1,2],'values':['17 cm','21 cm'],'quote_digests':[digest(x['quote']) for x in c['sources']]}
  assert step['message']=='Odczytane deklaracje są sprzeczne; zachowuję oba cytaty, nie rozstrzygam odpowiedzi.'
  assert 'Nie rozstrzygam, która jest prawdziwa.' in answer and all(x['quote'] in answer for x in c['sources'])
 else:
  assert c['id'] in ('material','assembly','metadata') and step['status']=='verified'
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
