"""QA-only locked synthetic HTTPS identities; actual loopback HTTP reads via adb reverse."""
import http.server,json,sys,threading
from pathlib import Path
A='https://opal-handbook.example.org/manual'
F='https://iron-handbook.example.com/missing'
R='https://cobalt-handbook.example.net/render-error'
B='https://amber-catalog.example.com/guide'
PORT=18727
EXPECTED=[['visual',A],['visual',A],['visual',F],['visual',R],['visual',A],['text',A],['visual',A],['visual',B],['text',B]]
A_VIS=['VISUAL A ONE','VISUAL A TWO','VISUAL A THREE','VISUAL A FOUR']
B_VIS='VISUAL B ONE'
A_TEXT='TEXT A FRESH. Masa wzorca Opal wynosi 58 kg w obudowie.'
B_TEXT='TEXT B FRESH. Masa wzorca Amber wynosi 63 kg w obudowie.'
TITLE_CODES={code:idx+1 for idx,code in enumerate(A_VIS+[B_VIS])}
ALL_URLS=[A,F,R,B]
def html(title,content):
 return ('<!doctype html><html><head><title>'+title+'</title></head><body><main><h1>'+title+'</h1><p>'+content+'</p></main></body></html>').encode('utf-8')
def serve(path):
 out=Path(path).resolve();assert not out.exists();out.touch();counts={};lock=threading.Lock()
 class Handler(http.server.BaseHTTPRequestHandler):
  def log_message(self,*a):pass
  def do_GET(self):
   u='https://'+self.headers.get('Host','')+self.path;lane=self.headers.get('X-Bob-QA-Lane','')
   assert all(self.headers.get(k) is None for k in ('Cookie','Authorization','Referer'))
   with lock:
    with out.open('a',encoding='utf-8') as f:f.write(json.dumps([lane,u])+'\n')
    k=(lane,u);counts[k]=counts.get(k,0)+1;n=counts[k]
   if lane not in ('visual','text') or u not in ALL_URLS:self.send_error(403);return
   if lane=='visual' and u==F:self.send_error(404);return
   if lane=='visual' and u==A and 1<=n<=4:body=html(A_VIS[n-1],'Publiczny dokument — syntetyczny odczyt numer '+str(n))
   elif lane=='visual' and u==B and n==1:body=html(B_VIS,'Publiczny dokument — syntetyczna nowa sesja.')
   elif lane=='visual' and u==R and n==1:body=html('RENDER ERROR FIXTURE','This body is fetched but the QA renderer response will be 503.')
   elif lane=='text' and u==A and n==1:body=html('Text A',A_TEXT)
   elif lane=='text' and u==B and n==1:body=html('Text B',B_TEXT)
   else:self.send_error(409);return
   self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 with http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Handler) as server:
  print('READY '+str(PORT),flush=True);server.serve_forever()
if __name__=='__main__':serve(sys.argv[1])
