import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_price_total064 as a
from research_price_total_fixture064 import Q,Q2,ASK,ASK6,EXPECTED,QUERIES,URLS,search,read
class NoModel:
 def complete(self,*args):raise AssertionError
class PriceTotal(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(a.request(ASK),12);self.assertEqual(a.request(ASK6),6)
  self.assertIsNone(a.request("A ile to kosztuje?"));self.assertIsNone(a.request("A ile to będzie za 99 miesięcy?"))
 def test_amount(self):
  from decimal import Decimal
  self.assertEqual(a.extract("Silnik Alfa: 12,49 zł miesięcznie"),(Decimal("12.49"),"PLN"))
  self.assertEqual(a.extract("Price 29.99 USD per month"),(Decimal("29.99"),"USD"))
  for q in ["from 12 PLN monthly","12–20 PLN monthly","1 000 PLN monthly","12 PLN per month and 120 PLN per year","12 PLN monthly per user","12 PLN monthly promotion","12 PLN yearly","not 12 PLN monthly","$12 per month"]:
   self.assertIsNone(a.extract(q),q)
 def test_invalid(self):
  self.assertEqual(a.answer(None,12),a.HOLD);self.assertEqual(a.answer({"kind":"research","adaptive_criterion064":"requirements"},12),a.HOLD)
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    with patch.object(web_search,"search",side_effect=search) as ss,patch.object(public_web,"read_url",side_effect=read) as rr:
     self.assertIn(a.HOLD,s.action("chat_send",{"text":ASK})["answer"])
     s.action("chat_send",{"text":Q});r=s.action("chat_send",{"text":ASK})
     self.assertIn(EXPECTED,r["answer"]);self.assertIn("[S1], [S2]",r["answer"])
     self.assertIn("74.94 PLN",s.action("chat_send",{"text":ASK6})["answer"])
     s.action("chat_send",{"text":Q2});self.assertIn(a.AMBIG,s.action("chat_send",{"text":ASK})["answer"])
     self.assertEqual([x.args[0] for x in ss.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in rr.call_args_list],URLS)
   finally:mem.db.close()
