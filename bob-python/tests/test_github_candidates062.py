import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
import gui,github_candidates062 as c,github_candidates_fixture062 as fix
class NoModel:
 def complete(self,*a):raise AssertionError
class Test(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(c.request("Znajdź gotowe rozwiązanie Godot pathfinding na GitHubie"),fix.Q)
  self.assertEqual(c.request("Znajdź gotowe rozwiązanie moje konto na GitHubie"),"")
  self.assertIsNone(c.request("Nie szukaj gotowego rozwiązania Godot"))
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   m=Memory(":memory:");s=gui.State(Workspace(td),m,NoModel())
   try:
    with patch.object(c.web_search,"specialized",side_effect=fix.search) as search,patch.object(c.ov,"fetch",side_effect=fix.fetch) as get:
     ans=s.action("chat_send",{"text":"Znajdź gotowe rozwiązanie Godot pathfinding na GitHubie"})["answer"]
     for x in ("demo/alpha","demo/beta","MIT","zarchiwizowane","A public Godot pathfinding example","Nie potwierdziłem README","Potwierdzone metadane: 2/2; dalsi kandydaci bez oceny: 1"):self.assertIn(x,ans)
     self.assertNotIn("demo/unread",ans);self.assertEqual(search.call_count,1);self.assertEqual(get.call_count,4)
     self.assertIn("Nie wysyłam prywatnego kontekstu",s.action("chat_send",{"text":"Znajdź gotowe rozwiązanie moje konto na GitHubie"})["answer"])
     self.assertEqual(search.call_count,1);self.assertEqual(get.call_count,4)
   finally:m.db.close()
