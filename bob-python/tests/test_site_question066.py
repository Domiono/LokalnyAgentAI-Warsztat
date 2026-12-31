import unittest,tempfile
from unittest.mock import patch
from site_question_fixture066 import *
import site_question066,web_search
class SiteQuestion066(unittest.TestCase):
 def test_state_natural_single_turn(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");state=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected search")),patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],URLS[:2]);self.assertIn("73 zł za dobę",result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"]);self.assertEqual([x.args[0] for x in r.call_args_list],READS)
    result=state.action("chat_send",{"text":BAD});self.assertIn("Nie odczytuję kont ani prywatnych danych",result["answer"]);self.assertEqual(r.call_count,3)
   mem.db.close()
 def test_failure_redirect_and_no_read_private(self):
  spec=site_question066.request(Q);self.assertEqual(spec,("example.com","cennik wynajmu"))
  with patch.object(public_web,"read_url",side_effect=ValueError("blocked")) as r:
   answer,a=site_question066.run(spec);self.assertIn("Nie udało mi się odczytać",answer);self.assertIsNone(a);self.assertEqual(r.call_count,1)
  with patch.object(public_web,"read_url",return_value=public_web.extract(b"<p>Fake content.</p>","https://example.org/")) as r:
   self.assertIsNone(site_question066.run(spec)[1]);self.assertEqual(r.call_count,1)
  self.assertEqual(site_question066.request(BAD),())
  self.assertEqual(site_question066.request("Czy jest cennik example.org na example.com?"),())
  self.assertIsNone(site_question066.request("Sprawdź na stronie example.com cennik"))
  self.assertIsNone(site_question066.request("Otwórz https://example.com"))
 def test_no_match(self):
  spec=site_question066.request("Czy jest instrukcja montazu na example.com?")
  with patch.object(public_web,"read_url",side_effect=read):
   answer,a=site_question066.run(spec);self.assertIsNone(a);self.assertIn("Nie potwierdziłem pasującego tekstu",answer)
