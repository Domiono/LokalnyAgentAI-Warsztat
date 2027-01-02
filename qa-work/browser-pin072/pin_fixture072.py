"""Fixed synthetic document reads, localhost-only. Exact order and no credentials."""
import argparse,http.server,threading,json
from pathlib import Path
PORT=18712
A='https://docs.example.org/manual/guide.html'
B='https://docs.example.org/manual/reference.html'
C='https://other.example.org/guide.html'
URLS=[A,B,C,A]
EXPECTED=[['docs.example.org','/manual/guide.html'],['docs.example.org','/manual/reference.html'],['other.example.org','/guide.html'],['docs.example.org','/manual/guide.html']]
BEFORE='Masa obudowy Talver wynosi';AFTER='w konfiguracji lokalnej.';UNIT='kg';QUESTION='Porownaj mase obudowy Talver.'
def row(n):return BEFORE+' '+str(n)+' kg '+AFTER
def page(n):return ('<html><body><main><p>'+row(n)+'</p><p>Opis techniczny obejmuje konfigurację urządzenia testowego.</p><p hidden>'+row(90)+'</p></main></body></html>').encode()
PAGES=[page(n) for n in (25,12,50,40)]
def dispatch(h):
 host=h.headers.get('Host');path=h.path;rec=getattr(h.server,'trace',None)
 if rec is not None:rec.append((host,path));n=len(rec)
 else:
  with h.server.trace_lock:
   h.server.trace_count+=1;n=h.server.trace_count
   with h.server.trace_path.open('a',encoding='utf-8') as f:f.write(json.dumps([host,path])+'\n')
 if n not in range(1,5) or [host,path]!=EXPECTED[n-1] or h.headers.get('Cookie') or h.headers.get('Authorization'):h.send_error(403);return
 raw=PAGES[n-1];h.send_response(200);h.send_header('Content-Type','text/html');h.send_header('Content-Length',str(len(raw)));h.send_header('Connection','close');h.end_headers();h.wfile.write(raw);h.wfile.flush()
class HTTP(http.server.BaseHTTPRequestHandler):
 def do_GET(self):dispatch(self)
 def log_message(self,*a):pass
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('trace',type=Path);a=p.parse_args();a.trace.write_text('');s=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),HTTP);s.trace_path=a.trace;s.trace_lock=threading.Lock();s.trace_count=0;print('READY '+str(PORT),flush=True);s.serve_forever()
