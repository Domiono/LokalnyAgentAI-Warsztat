"""One actual loopback HTML document, two observed versions, no external read."""
import argparse,http.server,threading,json
from pathlib import Path
PORT=18711;URL='https://talver.example.org/manual';HOST='talver.example.org';PATH='/manual'
QUESTION='Porownaj mase obudowy Talver.';BEFORE='Masa obudowy Talver wynosi';UNIT='kg';AFTER='w konfiguracji lokalnej.';OLD=BEFORE+' 25 '+UNIT+' '+AFTER;NEW=BEFORE+' 40 '+UNIT+' '+AFTER
EXPECTED=[[HOST,PATH],[HOST,PATH]]
def html(row):return ('<html><body><main><p>'+row+'</p><p>Opis techniczny obejmuje konfigurację urządzenia testowego.</p><p hidden>'+BEFORE+' 90 kg '+AFTER+'</p></main></body></html>').encode()
PAGES=(html(OLD),html(NEW))
def dispatch(h):
 host=h.headers.get('Host');path=h.path;rec=getattr(h.server,'trace',None)
 if rec is not None:rec.append((host,path));n=len(rec)
 else:
  with h.server.trace_lock:
   h.server.trace_count+=1;n=h.server.trace_count
   with h.server.trace_path.open('a',encoding='utf-8') as f:f.write(json.dumps([host,path])+'\n')
 if host!=HOST or path!=PATH or n not in (1,2) or h.headers.get('Cookie') or h.headers.get('Authorization'):h.send_error(403);return
 raw=PAGES[n-1];h.send_response(200);h.send_header('Content-Type','text/html');h.send_header('Content-Length',str(len(raw)));h.send_header('Connection','close');h.end_headers();h.wfile.write(raw);h.wfile.flush()
class HTTP(http.server.BaseHTTPRequestHandler):
 def do_GET(self):dispatch(self)
 def log_message(self,*a):pass
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('trace',type=Path);a=p.parse_args();a.trace.write_text('');s=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),HTTP);s.trace_path=a.trace;s.trace_lock=threading.Lock();s.trace_count=0;print('READY '+str(PORT),flush=True);s.serve_forever()
