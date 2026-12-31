import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web,research_pair_ram063 as m
from research_pair_ram_fixture063 import Q,ASK,QUERIES,URLS,EXPECTED,search,read
class NoModel:
 def complete(self,*a):raise AssertionError
class Ram(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(m.extract("minimum of 4 GB RAM")[0],4)
  for t in ("minimum of 4 GB","recommended RAM 4 GB","minimum RAM 4 GB VRAM","minimum RAM 4 GB; 8 GB storage"):
   self.assertIsNone(m.extract(t),t)
  self.assertEqual(m.answer({}),m.HOLD)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    with patch.object(web_search,"search",side_effect=search) as searches, patch.object(public_web,"read_url",side_effect=read) as reads:
     first=s.action("chat_send",{"text":Q})["answer"];self.assertIn("Oba tematy",first)
     result=s.action("chat_send",{"text":ASK})["answer"]
     self.assertIn(EXPECTED,result);self.assertIn("Silnik Beta wymaga więcej",result)
     self.assertEqual([x.args[0] for x in searches.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in reads.call_args_list],URLS)
     a=s.chat.last_anchor()
     self.assertIn(EXPECTED,m.answer(a))
     a["read_sources"][1]["excerpts"]=["Silnik Beta system requirements: minimum RAM: 8 GiB for synthetic program."]
     self.assertEqual(m.answer(a),m.HOLD)
   finally:memory.db.close()
