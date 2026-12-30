import tempfile,unittest
from unittest.mock import patch
import gui,public_web,web_search,research
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected local inference")
class TestExplicitResearch(unittest.TestCase):
 def test_query_and_privacy(self):
  for q,expected in [("Przeszukaj internet o kompostowaniu liści","kompostowaniu liści"),("Czy możesz przeszukać internet na temat kompostowania liści?","kompostowania liści"),("Przeszukaj sieć: kompostowaniu liści, podaj źródła","kompostowaniu liści")]:
   self.assertEqual(research.explicit_read_query(q),expected)
  for q in ["Przeszukaj internet o moim koncie","Przeszukaj internet o tokenie API","Przeszukaj internet o C:/private.txt"]:
   self.assertEqual(research.explicit_read_query(q),"")
  for q in ["Nie przeszukuj internetu","czy możesz przeszukiwać internet ?","Przeszukaj internet"]:
   self.assertIsNone(research.explicit_read_query(q))
 def test_actual_read_and_no_network_for_private(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   url="https://example.org/poradnik"
   with patch.object(web_search,"search",return_value={"links":[{"url":url,"snippet":"stary wynik 99"}]}) as find,patch.object(public_web,"read_url",return_value=public_web.extract("<p>Kompostowanie liści wymaga wilgotności, powietrza i czasu.</p>".encode(),url)) as read:
    answer=state.action("chat_send",{"text":"Czy możesz przeszukać internet na temat kompostowania liści?"})["answer"]
    self.assertIn("Kompostowanie liści wymaga wilgotności",answer);self.assertNotIn("stary wynik",answer);read.assert_called_once_with(url);find.assert_called_once()
    state.action("chat_send",{"text":"Przeszukaj internet o moim koncie"})
    self.assertEqual(find.call_count,1);self.assertEqual(read.call_count,1)
   mem.db.close()
