"""Actual loopback HTTP fixture for known workflow lookup; no GitHub traffic."""
import base64,json,threading
from http.server import BaseHTTPRequestHandler,HTTPServer
PREFIX="/repos/Example/Workshop"
WF="/actions/workflows/creative.yml"
SHA="a"*40
BLOB="b"*40
BRANCH="local-agent/"+"1"*16
class LocalWorkshop:
 def __init__(self,port=0,mode_reader=None):
  self.mode="active";self.calls=[];self.wid=733;self.mode_reader=mode_reader
  state=self
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_GET(self):
    assert self.headers.get("Authorization")=="Bearer github_pat_synthetic"
    state.calls.append(("GET",self.path))
    path=self.path.removeprefix(PREFIX)
    status=200
    if path=="":out={"full_name":"Example/Workshop","default_branch":"main","private":True}
    elif path=="/actions/workflows?per_page=30":
     out={"total_count":382,"workflows":[{"id":i+1,"name":"Other","path":f".github/workflows/other{i}.yml","state":"active"} for i in range(30)]}
    elif path==WF:
     mode=state.mode_reader() if state.mode_reader else state.mode
     if mode in ("missing","unauthorized","limited"):
      status={"missing":404,"unauthorized":401,"limited":403}[mode];out={}
     else:
      out={"id":state.wid,"name":"Generator Blender","path":".github/workflows/other.yml" if mode=="mismatch" else ".github/workflows/creative.yml","state":"disabled_manually" if mode=="disabled" else "active"}
    elif path.startswith("/git/ref/heads/"):
     branch=path.split("/git/ref/heads/",1)[1];out={"ref":"refs/heads/"+branch,"object":{"sha":SHA}}
    elif path.startswith("/contents/creative/recipe.json?ref="):
     raw=b'{"old":"example"}\n';out={"type":"file","encoding":"base64","size":len(raw),"content":base64.b64encode(raw).decode(),"sha":BLOB}
    else:status=404;out={}
    raw=json.dumps(out).encode();self.send_response(status);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
   def do_POST(self):state.calls.append(("POST",self.path));self.send_error(403)
   do_PUT=do_POST
  self.server=HTTPServer(("127.0.0.1",port),Handler)
  self.url="http://127.0.0.1:"+str(self.server.server_port)
  self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
 def close(self):self.server.shutdown();self.server.server_close();self.thread.join()
