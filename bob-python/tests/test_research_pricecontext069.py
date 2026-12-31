import unittest,tempfile
from unittest.mock import patch
from research_pricecontext_fixture069 import *
import web_search
class PriceContext(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    initial=state.action("chat_send",{"text":Q});self.assertIn("Nie potwierdziłem jednej porównywalnej stawki miesięcznej",initial["answer"]);bad=state.action("chat_send",{"text":ASK})
    self.assertIn(HELD,bad["answer"]);self.assertNotIn("suma wyniesie",bad["answer"])
    a=state.chat.last_anchor()
    self.assertIn(FIRST,a["read_sources"][0]["excerpts"]);self.assertIn(ALT,a["read_sources"][1]["excerpts"])
    state.action("chat_send",{"text":Q2});good=state.action("chat_send",{"text":ASK})
    self.assertIn("suma wyniesie 149.88 PLN",good["answer"])
    self.assertEqual(s.call_count,2);self.assertEqual(r.call_count,4)
   mem.db.close()
 def test_exact_topic_and_separate_caveats(self):
  import research_price_context069 as ctx
  def row(xs):
   return {"kind":"web","excerpts":xs,"citation_indexes":[0],"body_indexes":list(range(len(xs)))}
  topic="Silnik Nova 2.10"
  good="Silnik Nova 2.10 price is 12.49 PLN per month for a fictional test program."
  wrong="Silnik Nova 2 and 10 price is 99 PLN per month for a fictional test program."
  caveat="Monthly price excludes VAT and additional costs without the support package."
  self.assertEqual(ctx.select(row([good,wrong]),topic,("price",)),([good],False))
  self.assertEqual(ctx.select(row([good,caveat]),topic,("price",)),([good],True))
  self.assertEqual(ctx.select(row([good.rstrip(".")]),topic,("price",)),([good.rstrip(".")],True))
  more=[good.replace("12.49",str(i)+".49") for i in range(10,15)]
  self.assertEqual(ctx.select(row(more),topic,("price",)),(more[:3],True))
