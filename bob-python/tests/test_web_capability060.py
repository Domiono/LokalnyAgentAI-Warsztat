"""Questions about Bob's real public-web capability never rely on the LLM."""
import unittest,tempfile
from unittest.mock import patch
import gui,public_web,web_search
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected local inference")
class TestWebCapability(unittest.TestCase):
 def test_exact_and_variants(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(public_web,"read_url",side_effect=AssertionError("Help must not read")) as read,patch.object(web_search,"search",side_effect=AssertionError("Help must not search")) as search:
    for q in ["czy możesz przeszukiwać internet ?","Czy potrafisz przeszukiwać sieć?","Czy jesteś w stanie szukać informacji w internecie?","Czy   umiesz przeglądać internet?","Masz dostęp do internetu?"]:
     self.assertEqual(public_web.wants_web(q),"help")
     a=state.action("chat_send",{"text":q})["history"][-1]
     text=a.get("content",a.get("text",""))
     self.assertIn("Mogę odczytywać publiczne strony",text)
     self.assertIn("Nie sprawdziłem teraz połączenia",text)
    read.assert_not_called();search.assert_not_called()
   mem.db.close()
 def test_commands_not_capability(self):
  for q in ("Przeszukaj internet o Blenderze","Czy możesz przeszukiwać internet w poszukiwaniu cen?","Nie możesz przeszukiwać internetu","Nie przeszukuj internetu"):
   self.assertNotEqual(public_web.wants_web(q),"help")
