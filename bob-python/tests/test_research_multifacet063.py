import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web,research_multifacet063 as m
from research_multifacet_fixture063 import Q,BAD,QUERIES,URLS,EXPECTED,search,read
class NoModel:
 def complete(self,*a):raise AssertionError
class Multi(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(m.request(Q),("Silnik Alfa","Silnik Beta","licencji","ceny"))
  self.assertEqual(m.request(BAD),())
  self.assertEqual(m.request("Porownaj w internecie Alfa i Beta pod katem licencji oraz licencji"),())
  self.assertIsNone(m.request("Porownaj w internecie Alfa i Beta pod katem ceny"))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    with patch.object(web_search,"search",side_effect=search) as searches, patch.object(public_web,"read_url",side_effect=read) as reads:
     result=s.action("chat_send",{"text":Q})["answer"]
     self.assertIn(EXPECTED,result);self.assertIn("Silnik Beta: brak potwierdzonego odczytu",result);self.assertIn("[S3]",result)
     # The successfully verified historical row is unchanged; a separate
     # rejected independent goal does not own those prior S identifiers.
     self.assertEqual(s.chat.last_anchor()["sources"],URLS)
     prior_id=s.chat.db.execute("SELECT MAX(id) FROM chat_messages").fetchone()[0]
     prior_detail=s.chat.db.execute("SELECT detail FROM chat_anchors WHERE message_id=?",(prior_id,)).fetchone()[0]
     self.assertIn("Nie wysyłam prywatnego",s.action("chat_send",{"text":BAD})["answer"])
     self.assertEqual([x.args[0] for x in searches.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in reads.call_args_list],URLS)
     self.assertIsNone(s.chat.last_anchor())
     self.assertEqual(s.chat.db.execute("SELECT detail FROM chat_anchors WHERE message_id=?",(prior_id,)).fetchone()[0],prior_detail)
     reply=s.action("chat_send",{"text":"Pokaż odczyt źródła S1","network_ceiling071":"local_only"})["answer"]
     self.assertIn("Najpierw",reply)
     self.assertFalse(any(u in reply for u in URLS))
     self.assertIsNone(s.chat.last_anchor())
     self.assertEqual([x.args[0] for x in searches.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in reads.call_args_list],URLS)
     self.assertEqual(s.chat.db.execute("SELECT detail FROM chat_anchors WHERE message_id=?",(prior_id,)).fetchone()[0],prior_detail)
   finally:memory.db.close()
