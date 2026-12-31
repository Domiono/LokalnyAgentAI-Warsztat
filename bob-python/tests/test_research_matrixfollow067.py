import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web
import research_matrix066 as m
from research_matrixfollow_fixture067 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class MatrixFollow(unittest.TestCase):
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(':memory:');s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as searches,patch.object(public_web,"read_url",side_effect=read) as reads:
    first=s.action("chat_send",{"text":Q});self.assertIn("2/2. Liczba wyszukiwań: 2.",first["answer"])
    second=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,second["answer"]);self.assertIn(BODY[0][1],second["answer"]);self.assertIn(BODY[2][0],second["answer"])
    self.assertEqual(second["history"][-1]["sources"],[URLS[0],URLS[2]])
    self.assertNotIn("UNVERIFIED",second["answer"])
    self.assertEqual([x.args[0] for x in searches.call_args_list],QUERIES)
    self.assertEqual([x.args[0] for x in reads.call_args_list],URLS)
    third=s.action("chat_send",{"text":"A jaka jest licencja?"});self.assertIn("Liczba wyszukiwań: 0.",third["answer"])
    self.assertEqual(searches.call_count,3);self.assertEqual(reads.call_count,3)
    hold=s.action("chat_send",{"text":"A co z moim kontem?"});self.assertIn("Nie wysyłam prywatnego kontekstu",hold["answer"]);self.assertEqual(searches.call_count,3)
   mem.db.close()
 def test_bad_anchor(self):
  self.assertIsNone(m.follow(FOLLOW,{}))
  self.assertEqual(m.follow(FOLLOW,{"kind":"research","natural_matrix066":[{"topic":"moj projekt"},{"topic":"Krita"}]}),())
