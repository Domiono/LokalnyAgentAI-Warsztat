import os,tempfile,threading,unittest,json
from http.server import HTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from unittest.mock import patch
from agent import LocalModel,request_json
from structured_context066 import activate,deactivate,LIMIT,COUNT,INCOMPLETE,prepare,guard

class Budget(unittest.TestCase):
 def setUp(self):
  self.owner=object();self.key="qa-synthetic"
  self.calls=[];self.prompt_tokens=15;self.finish="stop";self.bad=False
  state=self
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_POST(self):
    body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
    state.calls.append((self.path,body))
    if self.path=="/apply-template":
     out={"prompt":"QA synthetic "+json.dumps(body["messages"],ensure_ascii=False)}
    elif self.path=="/tokenize":
     out={"tokens":[1]*state.prompt_tokens if not state.bad else ["bad"]}
    else:out={"choices":[{"finish_reason":state.finish,"message":{"content":json.dumps({"text":"value = 5\n"})}}]}
    raw=json.dumps(out).encode();self.send_response(200);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
  self.s=HTTPServer(("127.0.0.1",0),Handler)
  self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start()
  self.port=self.s.server_port;activate(self.owner,self.port,self.key,3072)
  self.env=patch.dict(os.environ,{"LOCAL_AGENT_API_KEY":self.key})
  self.env.start();os.environ.pop("LOCAL_AGENT_MODEL_MODE",None)
  self.model=LocalModel(self.port)
 def tearDown(self):
  deactivate(self.owner);self.env.stop();self.s.shutdown();self.s.server_close();self.t.join()
 def test_full_source_limit_then_recovery_no_inference(self):
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/"test.py";source="value = 1\n";path.write_text(source)
   self.prompt_tokens=2000
   with self.assertRaisesRegex(ValueError,LIMIT[:18]):
    self.model.edit_file("test.py",source,"Zmień 1 na 5",[])
   self.assertEqual([x[0] for x in self.calls],["/apply-template","/tokenize"])
   self.assertIn(source,self.calls[0][1]["messages"][1]["content"]);self.assertEqual(path.read_text(),source)
   self.prompt_tokens=1424 # exactly 3072-1600-48
   self.assertEqual(self.model.edit_file("test.py",source,"Zmień 1 na 5",[]),"value = 5\n")
   self.assertEqual(self.calls[-1][1],self.calls[-3][1])
   self.assertEqual(path.read_text(),source)
 def test_length_even_valid_json_is_refused_and_next_works(self):
  self.finish="length"
  with self.assertRaisesRegex(ValueError,INCOMPLETE[:18]):self.model.edit_file("test.py","x=1","fix",[])
  self.finish="stop"
  self.assertEqual(self.model.edit_file("test.py","x=1","fix",[]),"value = 5\n")
  self.bad=True;self.calls.clear()
  with self.assertRaisesRegex(ValueError,COUNT[:18]):self.model.edit_file("test.py","x=1","fix",[])
  self.assertEqual([x[0] for x in self.calls],["/apply-template","/tokenize"])
 def test_endpoint_lifecycle_scope(self):
  body={"messages":[{"role":"user","content":"QA"}],"response_format":{},"max_tokens":20}
  self.assertFalse(guard(self.model.url,{"Authorization":"Bearer wrong"},body))
  self.assertFalse(guard("https://127.0.0.1:"+str(self.port)+"/v1/chat/completions",{"Authorization":"Bearer "+self.key},body))
  deactivate(object())
  self.assertTrue(guard(self.model.url,{"Authorization":"Bearer "+self.key},body))
  deactivate(self.owner)
  self.assertFalse(guard(self.model.url,{"Authorization":"Bearer "+self.key},body))
if __name__=="__main__":unittest.main()
