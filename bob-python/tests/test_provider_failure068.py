import tempfile,unittest,socket
from unittest.mock import patch
import gui,web_search,public_web,research_stop059 as stop,search_failure068 as failure
from agent import Workspace,Memory
from provider_failure_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class ProviderFailure068(unittest.TestCase):
 def test_state_real_failure_type_chain_and_separate_fallback(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"general_html",side_effect=general) as g,patch.object(web_search,"specialized",side_effect=specialized) as f,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertIn(ERROR_NOTE,one["answer"]);self.assertNotIn("DO_NOT_DISPLAY_PRIVATE_ERROR",one["answer"]);self.assertEqual(s.chat.last_anchor()["sources"],[])
    two=s.action("chat_send",{"text":TECH});self.assertIn(TECH_NOTE,two["answer"]);self.assertNotIn("DO_NOT_DISPLAY_PRIVATE_ERROR",two["answer"]);self.assertEqual(s.chat.last_anchor()["sources"],[])
    three=s.action("chat_send",{"text":CHALLENGE});self.assertIn(BODY,three["answer"]);self.assertIn("Wyniki tylko z polskiej Wikipedii",three["answer"]);self.assertEqual(s.chat.last_anchor()["sources"],[CHALLENGE_PAGE]);self.assertEqual(rd.call_count,1)
    self.assertEqual([x.args[0] for x in g.call_args_list],[QUERY,TECH_QUERY,CHALLENGE_QUERY]);self.assertEqual([x.args for x in f.call_args_list],[("wiki",QUERY),("github",TECH_QUERY),("wiki",TECH_QUERY),("wiki",CHALLENGE_QUERY)])
   mem.db.close()
 def test_stop_between_fallbacks(self):
  cancelled=False
  def bad(scope,q):
   nonlocal cancelled
   cancelled=True;raise socket.gaierror("not public")
  with patch.object(web_search,"general_html",side_effect=socket.gaierror("not public")),patch.object(web_search,"specialized",side_effect=bad) as f,stop.observe(lambda _:None,lambda:cancelled):
   stop.begin()
   with self.assertRaises(stop.Cancelled):web_search.search(TECH_QUERY)
   f.assert_called_once_with("github",TECH_QUERY)
 def test_reason_allowlist(self):
  self.assertEqual(failure.reason(ValueError("Wyszukiwarka wymaga dodatkowego sprawdzenia. Nie omijam go.")),"dodatkowe sprawdzenie (nie omijam)")
  self.assertEqual(failure.reason(ValueError("unexpected SECRET")),"nie potwierdziłem treści")
