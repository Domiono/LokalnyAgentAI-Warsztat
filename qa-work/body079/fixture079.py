import os,json,html,http.server,sys
from pathlib import Path
C=json.loads(Path(__file__).with_name('locked.json').read_text())
PAIR=[
 {"url":"https://fir-tech.example.net/axle","title":"Nosnosc osi Fir 88 kg","description":"Nosnosc osi Fir wynosi 90 kg.","body":"Nosnosc osi Fir wynosi 32 kg wedlug instrukcji serwisowej.","query":"nosnosc osi Fir","forbidden":["88 kg","90 kg"]},
 {"url":"https://oak-tech.example.com/axle","title":"Nosnosc osi Fir 92 kg","description":"Nosnosc osi Fir wynosi 94 kg.","body":"Nosnosc osi Fir wynosi 36 kg wedlug instrukcji serwisowej.","query":"nosnosc osi Fir","forbidden":["92 kg","94 kg"]}
]
PAGES={c['url']:c for c in C+PAIR}
PORT=18714
EXPECTED=[[u.split('/')[2],'/'+u.split('/',3)[3]] for u in PAGES]
PAIR_QUERY="Porownaj strony "+PAIR[0]['url']+" i "+PAIR[1]['url']+" pod katem nosnosc osi Fir"
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  u='https://'+self.headers['Host']+self.path
  if u not in PAGES:
   self.send_error(404);raise AssertionError('unapproved synthetic request')
  c=PAGES[u];raw=('<html><head><title>'+html.escape(c['title'])+'</title><meta name="description" content="'+html.escape(c['description'])+'"></head><body><main><p>'+html.escape(c['body'])+'</p><p hidden>'+html.escape(c.get('hidden',''))+'</p></main></body></html>').encode()
  with self.server.trace.open('a',encoding='utf-8') as f:f.write(json.dumps([self.headers['Host'],self.path],ensure_ascii=False,separators=(',',':'))+'\n')
  self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
if __name__=='__main__':
 assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and len(sys.argv)==2
 with http.server.HTTPServer(('127.0.0.1',PORT),Handler) as s:
  s.trace=Path(sys.argv[1]);s.trace.write_text('',encoding='utf-8');print('READY '+str(PORT),flush=True);s.serve_forever()
