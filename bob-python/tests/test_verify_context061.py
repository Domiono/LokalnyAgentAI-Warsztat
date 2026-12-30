import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web,verify_context061
from agent import Workspace,Memory

class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")

class TestVerify(unittest.TestCase):
 def test_policy(self):
  for t in ("Sprawdź w internecie", "Sprawdź to w internecie!", "Zweryfikuj te informacje w sieci","Teraz sprawdź jeszcze raz w internecie"):
   self.assertTrue(verify_context061.requested(t),t)
  for t in ("Sprawdź w internecie fotosyntezę","Czy sprawdzisz internet?","Nie sprawdzaj w internecie"):
   self.assertFalse(verify_context061.requested(t),t)
  self.assertEqual(verify_context061.plan(None,"Czym jest fotosynteza?"),("fresh","fotosynteza"))
  for prior in ("Moje hasło do konta", "Napraw mój projekt","Napisz bajkę","Gdzie mieszka Jan Kowalski?", "Co to znaczy moje dane osobowe?"):
   self.assertEqual(verify_context061.plan(None,prior)[0],"hold",prior)
  for a in ({"kind":"project_read"},{"kind":"research","research_site":"example.org","sources":["https://example.org"]},{"kind":"search","scope":"issue_detail060","query":"q","links":[{}]}):
   self.assertEqual(verify_context061.plan(a,"Czym jest fotosynteza?")[0],"hold")
 def test_actual_conversation(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   urls=["https://example.org/a","https://example.net/b"]
   result={"query":"fotosynteza","provider":"fixture","links":[{"url":u,"label":"Fotosynteza","snippet":"STALE"} for u in urls]}
   with patch.object(web_search,"search",return_value=result) as search,patch.object(public_web,"read_url",side_effect=lambda u:public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)) as read:
    r=s.action("chat_send",{"text":"Sprawdź to w internecie"});self.assertIn("Podaj konkretny publiczny temat",r["answer"]);self.assertEqual(search.call_count,0)
    s.action("chat_send",{"text":"Wyszukaj w internecie fotosynteza"});self.assertEqual(search.call_count,1);self.assertEqual(read.call_count,0)
    r=s.action("chat_send",{"text":"Sprawdź to w internecie"})
    self.assertEqual(search.call_count,1);self.assertEqual(read.call_count,2);self.assertIn("bez ponownego wyszukiwania",r["answer"]);self.assertNotIn("STALE",r["answer"]);self.assertEqual(r["history"][-1]["sources"],urls)
    r=s.action("chat_send",{"text":"Zweryfikuj te informacje w sieci"})
    self.assertEqual(search.call_count,2);self.assertEqual(read.call_count,4);self.assertEqual(r["history"][-1]["sources"],urls)
    with patch.object(web_search,"search",side_effect=OSError("test offline")):
     r=s.action("chat_send",{"text":"Sprawdź w internecie"});self.assertIn("Nie będę zgadywać",r["answer"]);self.assertEqual(read.call_count,4)
   mem.db.close()
if __name__=="__main__":unittest.main()
