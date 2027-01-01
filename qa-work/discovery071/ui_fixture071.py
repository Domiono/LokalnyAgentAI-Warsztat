"""One fixed synthetic provider fixture, actual loopback HTTP; no public TLS/DNS."""
import argparse,http.server,urllib.parse,json,html,threading
from pathlib import Path
QUERY='wymagania norvel dotyczace pamieci';QUESTION='Jakie sa wymagania Norvel dotyczace pamieci?';LABEL='Norvel pamiec'
A='https://norvel-1.example.org/docs';B='https://norvel-2.example.org/docs';DOMAIN='html.duckduckgo.com'
PORT=18710
S1='Jawny fragment pierwszej dokumentacji';S2='Jawny fragment drugiej dokumentacji'
ROW_A='Norvel pamiec: 64 MiB.';ROW_B='Norvel pamiec: 96 MiB.'
def link(url,text,attrs='',cls='result__a'):
 return '<a class="'+cls+'" href="'+html.escape(url,quote=True)+'" '+attrs+'>'+text+'</a>'
DECOYS=[f'https://norvel-decoy-{i}.example.org/docs' for i in range(1,6)]
SEARCH='<html><body><main>'+''.join(['<div inert="false">'+link(DECOYS[0],'DECOY HIDDEN')+'</div>',link(DECOYS[1],'DECOY SPONSORED','rel="nofollow SPONSORED"'),'<aside hidden>'+link(DECOYS[2],'DECOY HIDDEN')+'</aside>','<div class="result--ad">'+link(DECOYS[3],'DECOY AD')+'</div>',link(DECOYS[4],'DECOY SPONSORED','rel="sponsored"'),link(A,'Norvel Alpha <span inert>FAKE TITLE</span>'),link(A,'FAKE SNIPPET','aria-hidden="true"','result__snippet'),link(A,'FAKE AD SNIPPET','rel="nofollow sponsored"','result__snippet'),link(A,S1+'<span hidden>FAKE CHILD</span>','','result__snippet'),link('https://NORVEL-1.EXAMPLE.ORG:443/docs','DECOY ALIAS'),link(B,'Norvel Beta','rel="nofollow"'),link(B,S2,'','result__snippet')])+'</main></body></html>'
PAGES={A:'<html><body><main><p>'+ROW_A+'</p><p>Pierwszy dokument techniczny zawiera jawne dane testowe o buforze.</p></main></body></html>',B:'<html><body><main><p>'+ROW_B+'</p><p>Drugi dokument techniczny zawiera jawne dane testowe o buforze.</p></main></body></html>'}
def dispatch(handler):
 host=handler.headers.get('Host');path=handler.path
 recorder=getattr(handler.server,'trace',None)
 if recorder is not None:recorder.append((host,path))
 if getattr(handler.server,'trace_path',None):
  with handler.server.trace_lock: # flushed by close before response
   with handler.server.trace_path.open('a',encoding='utf-8') as f:f.write(json.dumps([host,path])+'\n')
 if handler.headers.get('Cookie') or handler.headers.get('Authorization'):handler.send_error(403);return
 if host==DOMAIN and urllib.parse.urlsplit(path).path=='/html/' and urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)=={'q':[QUERY]}:raw=SEARCH.encode()
 elif 'https://'+str(host)+path in PAGES:raw=PAGES['https://'+host+path].encode()
 else:handler.send_error(403);return
 handler.send_response(200);handler.send_header('Content-Type','text/html');handler.send_header('Content-Length',str(len(raw)));handler.send_header('Connection','close');handler.end_headers();handler.wfile.write(raw);handler.wfile.flush()
class HTTP(http.server.BaseHTTPRequestHandler):
 def do_GET(self):dispatch(self)
 def log_message(self,*a):pass
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('trace',type=Path);a=p.parse_args();a.trace.write_text('');s=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),HTTP);s.trace_path=a.trace;s.trace_lock=threading.Lock();print('READY '+str(PORT),flush=True);s.serve_forever()
