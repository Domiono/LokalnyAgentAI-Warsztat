import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web,research_drift067 as m
from research_drift_fixture067 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class Drift(unittest.TestCase):
 def test_chat(self):
  calls=[]
  def fetch(u):
   calls.append(u);return read(u,calls.count(u)>1)
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(':memory:');s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as searches,patch.object(public_web,"read_url",side_effect=fetch):
    first=s.action("chat_send",{"text":Q});self.assertEqual(first["history"][-1]["sources"],URLS)
    a=s.chat.last_anchor()
    result=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,result["answer"]);self.assertIn(BEFORE,result["answer"]);self.assertIn(AFTER,result["answer"])
    self.assertNotIn("99 kg",result["answer"]);self.assertEqual(s.chat.last_anchor(),a);self.assertEqual(calls,URLS+URLS[:1]);self.assertEqual(searches.call_count,1)
   mem.db.close()
 def test_ambiguity_and_missing(self):
  row={"kind":"web","excerpts":[BEFORE],"citation_indexes":[0]}
  self.assertIn("nierozstrzygnięte 1",m.report(row,[AFTER,AFTER.replace("7 kg","8 kg")],1));self.assertIn("nadal obecne 1",m.report(row,[BEFORE,AFTER],1))
  self.assertIsNone(m.report({"kind":"web","excerpts":[BEFORE]},[AFTER],1))
