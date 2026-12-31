"""Actual local HTTP transport: second artifact list would point elsewhere."""
import hashlib,json,threading
from http.server import BaseHTTPRequestHandler,HTTPServer
from remote_media_fixture067 import noise_png,zip_bytes
PREFIX="/repos/Example/Workshop"
def photo(seed):
 png=noise_png(512,512,seed)
 archive=zip_bytes([("image.png",png),("report.json",json.dumps({"sha256":hashlib.sha256(png).hexdigest()}).encode())])
 return png,archive
class LocalArtifacts:
 def __init__(self,port=0,mode="race"):
  self.mode=mode;self.calls=[];self.list_reads=0;self.a,self.za=photo(701);self.b,self.zb=photo(702)
  state=self
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_GET(self):
    state.calls.append(("GET",self.path))
    status=200
    if self.path==PREFIX:out={"full_name":"Example/Workshop","default_branch":"main","private":True}
    elif self.path==PREFIX+"/actions/runs/733":out={"id":733,"status":"completed","conclusion":"success","workflow_id":12,"head_branch":"local-agent/1111111111111111"}
    elif self.path==PREFIX+"/actions/runs/733/artifacts?per_page=25":
     state.list_reads+=1
     chosen=52 if state.list_reads==1 else 53
     rows=[{"id":chosen,"name":"ai-image","size_in_bytes":len(state.za if chosen==52 else state.zb),"expired":False}]
     if state.mode=="ambiguous":rows.append({"id":54,"name":"realistic-image","size_in_bytes":len(state.zb),"expired":False})
     out={"total_count":26 if state.mode=="limited" else len(rows),"artifacts":rows}
    elif self.path==PREFIX+"/actions/artifacts/52/zip":
     if state.mode=="expired":self.send_error(404);return
     self.binary(state.za);return
    elif self.path==PREFIX+"/actions/artifacts/53/zip":self.binary(state.zb);return
    else:status=404;out={}
    raw=json.dumps(out).encode();self.send_response(status);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
   def binary(self,raw):
    self.send_response(200);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
   def do_POST(self):state.calls.append(("POST",self.path));self.send_error(403)
  self.server=HTTPServer(("127.0.0.1",port),Handler);self.url="http://127.0.0.1:"+str(self.server.server_port)
  self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
 def close(self):self.server.shutdown();self.server.server_close();self.thread.join()
if __name__=="__main__":
 import sys
 from pathlib import Path
 dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
 for label,seed in [("a",701),("b",702)]:
  png,archive=photo(seed);(dest/(label+".png")).write_bytes(png);(dest/(label+".zip")).write_bytes(archive)
