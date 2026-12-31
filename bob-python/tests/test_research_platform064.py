import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_platform064 as a
from research_platform_fixture064 import Q,FOLLOW,BAD,EXPECTED,QUERIES,URLS,search,read
class NoModel:
 def complete(self,*args):raise AssertionError
class PlatformTest(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(a.request(Q,None),("Silnik Alfa","Android"));self.assertEqual(a.request(FOLLOW,None),());self.assertEqual(a.request(BAD,None),())
  self.assertIsNone(a.request("Czy ten model nadaje sie do gry na telefon?",None))
 def test_claims(self):
  def row(s):return {"kind":"web","excerpts":[s],"citation_indexes":[0]}
  self.assertEqual(a.claims(row("Silnik Alfa does not support Windows."),"Silnik Alfa","Windows"),[("no","Silnik Alfa does not support Windows.")])
  for s in ["Silnik Alfa supports Windows apps on Android.","Silnik Alfa supports Windows if installed separately.","Silnik Alfa supports Windows?","Silnik Alfa mentions Windows."]:
   self.assertEqual(a.claims(row(s),"Silnik Alfa","Windows"),[])
 def test_private(self):
  with patch.object(web_search,"search",side_effect=AssertionError):self.assertIn(a.HOLD,a.run(a.request(BAD,None))[0])
 def test_actual(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    with patch.object(web_search,"search",side_effect=search) as ss,patch.object(public_web,"read_url",side_effect=read) as rr:
     self.assertIn(a.HOLD,s.action("chat_send",{"text":FOLLOW})["answer"])
     r=s.action("chat_send",{"text":Q});self.assertIn(EXPECTED,r["answer"]);self.assertNotIn("decoy",r["answer"]);self.assertEqual(r["history"][-1]["sources"],URLS[1:3])
     r=s.action("chat_send",{"text":FOLLOW});self.assertIn("deklaracje są sprzeczne",r["answer"]);self.assertEqual(r["history"][-1]["sources"],URLS[3:])
     self.assertEqual([x.args[0] for x in ss.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in rr.call_args_list],URLS)
   finally:mem.db.close()
