import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_jsondoc_fixture069 as f
class JSONDoc(unittest.TestCase):
 def test_strict_public_json_and_sensitive_bounds(self):
  import json_document069
  for raw,url in ((b'{"x":1,"x":2}',f.DOC_URL),(b'{"x":NaN}',f.DOC_URL),(b'{"x":"\xff"}',f.DOC_URL),(b'{"x":"'+b'a'*65536+b'"}',f.DOC_URL),(b'{"x":1}',f.URL)):
   with self.assertRaises((ValueError,UnicodeError)):public_web.extract(raw,url,"application/json")
  parsed=public_web.extract(f.DATA.encode(),f.DOC_URL,"application/json")[json_document069.KEY]
  self.assertEqual(parsed["fields"],[["/enabled","boolean","true"],["/limits/maxRequests","number","128"],["/limits/ratio","number","0.125"],["/release/version","string","2.5.0"]]);self.assertEqual(parsed["omitted"],2)
  a={"kind":"web","url":f.DOC_URL,json_document069.KEY:parsed}
  self.assertIn("Nie potwierdziłem",json_document069.answer(a,"/limits/maxrequests"))
  self.assertNotIn("128",json_document069.answer(a,"version"))
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(public_web,"read_url",side_effect=f.read) as r:
    state.action("chat_send",{"text":f.Q})
    result=state.action("chat_send",{"text":f.BAD});self.assertIn("Nie potwierdziłem",result["answer"])
    result=state.action("chat_send",{"text":f.DOC});self.assertIn(f.EXPECTED,result["answer"]);self.assertIn("/release/version",result["answer"]);self.assertNotIn("SYNTHETIC_SECRET",result["answer"])
    result=state.action("chat_send",{"text":f.FOLLOW});self.assertIn("/release/version",result["answer"]);self.assertIn("2.5.0",result["answer"]);self.assertNotIn("/limits/maxRequests",result["answer"])
    result=state.action("chat_send",{"text":f.POINTER});self.assertIn("/limits/maxRequests",result["answer"]);self.assertIn("128",result["answer"])
    result=state.action("chat_send",{"text":f.MISSING});self.assertIn("Nie potwierdziłem",result["answer"])
    self.assertEqual(s.call_count,1);self.assertEqual([x.args[0] for x in r.call_args_list],[f.URL,f.BAD_URL,f.DOC_URL])
   mem.db.close()
if __name__=="__main__":unittest.main()
