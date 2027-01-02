"""Bound exact fictional public requests; actual local HTTP only."""
import json,http.server,sys,html
from pathlib import Path
from urllib.parse import urlencode
CASES=json.loads(Path(__file__).with_name('cases.json').read_text())
DDG='html.duckduckgo.com';HOSTS=('refresh-a.example.org','refresh-b.example.com','refresh-c.example.net');PORT=18718
def query(c):return 'Przeszukaj internet o '+c['query']
def urls(c):return ['https://'+h+'/'+c['id'] for h in HOSTS[:len(c['old'])]]
def initial(c):return [[DDG,'/html/?'+urlencode({'q':c['query']})]]+[[h,'/'+c['id']] for h in HOSTS[:len(c['old'])]]
def follow(c):return [[HOSTS[i-1],'/'+c['id']] for i in c['selection']]
TRACE=[x for c in CASES for x in initial(c)+follow(c)]
SEQ=[]
for c in CASES:
 SEQ.extend([(c,-1,False)]+[(c,i,False) for i in range(len(c['old']))]+[(c,i-1,True) for i in c['selection']])
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  h=self.headers.get('Host');assert not self.headers.get('Cookie') and not self.headers.get('Authorization')
  trace=self.server.trace;k=len(trace.read_text().splitlines());row=[h,self.path]
  with trace.open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
  raw=None
  if k<len(TRACE) and row==TRACE[k]:
   c,i,fresh=SEQ[k]
   if i==-1:raw='<html><body>'+''.join('<div class="result"><a class="result__a" href="'+u+'">Publiczne dane</a></div>' for u in urls(c))+'</body></html>'
   else:
    text=c['fresh' if fresh else 'old'][i]
    date=c['dates_new' if fresh else 'dates_old'][i]
    if text:raw='<html><head><title>Publiczne dane</title><meta property="article:published_time" content="'+date+'"></head><body><p>'+html.escape(text)+'</p><p hidden>Ukryty niezweryfikowany pomiar 999 kg</p></body></html>'
  body=(raw or '').encode();self.send_response(200 if raw else 404);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(body)));self.send_header('Connection','close');self.end_headers();self.wfile.write(body)
 def do_POST(self):raise AssertionError('no external writes')
 def log_message(self,*a):pass
if __name__=='__main__':
 trace=Path(sys.argv[1]);trace.write_text('');s=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler);s.trace=trace;print('READY '+str(PORT),flush=True);s.serve_forever()
