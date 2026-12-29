import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web,research_follow054
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestFollow(unittest.TestCase):
 def test_positive_negative(self):
  for t in ("Przeczytaj te wyniki","Sprawdź źródła z tych wyników i podsumuj","Otwórz wszystkie znalezione wyniki wyszukiwania","Proszę, przejrzyj powyższe wyniki"):
   self.assertTrue(research_follow054.requested(t),t)
  for t in ("Sprawdź plik wynik.py","Przeczytaj wyniki badań","Sprawdź wyniki i napisz kod","Napisz o wynikach"):
   self.assertFalse(research_follow054.requested(t),t)
  self.assertIsNone(research_follow054.saved({"kind":"search","query":"token test","links":[{}]}))
 def test_actual_chat_followup(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   urls=["https://example.org/a","https://example.net/b"]
   lookup={"query":"fotosynteza","provider":"fixture","links":[{"url":u,"label":"Fotosynteza","snippet":""} for u in urls]}
   with patch.object(web_search,"search",return_value=lookup) as search,patch.object(public_web,"read_url",side_effect=lambda u:public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)) as read:
    self.assertIn("Najpierw wyszukaj",s.action("chat_send",{"text":"Przeczytaj wyniki"})["answer"])
    self.assertEqual(read.call_count,0)
    s.action("chat_send",{"text":"Wyszukaj w internecie fotosynteza"})
    self.assertEqual(search.call_count,1);self.assertEqual(read.call_count,0)
    r=s.action("chat_send",{"text":"Przeczytaj te wyniki i podsumuj"})
    self.assertEqual(search.call_count,1);self.assertEqual(read.call_count,2);self.assertIn("bez ponownego wyszukiwania",r["answer"]);self.assertEqual(r["history"][-1]["sources"],urls)
   mem.db.close()
if __name__=="__main__":unittest.main()
