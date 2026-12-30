import tempfile,unittest
from unittest.mock import patch
import gui,web_search,public_web,research_refine061 as r
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestRefine(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(r.request("A ile to kosztuje?"),"cena koszt")
  self.assertEqual(r.request("A czy on jest darmowy?"),"cena bezpłatny")
  self.assertEqual(r.request("A jakie ma wymagania sprzętowe?"),"wymagania sprzętowe systemowe")
  a={"kind":"research","research_query":"kompostownik","sources":["https://example.org/a"]}
  self.assertEqual(r.plan(a,r.request("A ile to kosztuje?")),("kompostownik","kompostownik cena koszt",None))
  self.assertEqual(r.plan({**a,"research_site":"example.org"},"licencja"),("kompostownik","kompostownik licencja","example.org"))
  for bad in ({**a,"research_direct":True},{"kind":"search","scope":"wiki","query":"kompostownik","links":[{}]},{**a,"research_query":"moje konto"}):
   self.assertIsNone(r.plan(bad,"licencja"))
  old={**a,"research_topic061":"kompostownik","research_query":"kompostownik cena koszt"}
  self.assertEqual(r.carry(old,{"kind":"research","research_query":"kompostownik cena koszt"})["research_topic061"],"kompostownik")
  special=r.carry({"kind":"search","scope":"wiki","query":"kompostownik"},{"kind":"research","research_query":"kompostownik","sources":["https://example.org/a"]})
  self.assertEqual(special["research_provider061"],"wiki")
  self.assertIsNone(r.plan(special,"licencja"))
  for bad in ("moje konto","token sekret","site:example.net","C:/plik"):
   self.assertIsNone(r.plan(a,bad),bad)
 def test_actual_context_and_scope(self):
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def search(q):
    urls={"kompostownik":"https://example.org/a","kompostownik cena koszt":"https://example.org/b","kompostownik wymiarami":"https://example.org/c"}
    return {"query":q,"provider":"Synthetic QA","links":[{"url":urls[q],"label":"Kompostownik","snippet":"STALE"}]}
   def read(u):
    body={"a":"Kompostownik służy do przetwarzania resztek organicznych na kompost.","b":"Kompostownik cena koszt wynosi 150 zł w tym syntetycznym poradniku.","c":"Kompostownik wymiary wynoszą 60 cm szerokości w tym poradniku."}[u[-1]]
    return public_web.extract(("<title>Kompostownik</title><p>"+body+"</p>").encode(),u)
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    s.action("chat_send",{"text":"Przeszukaj internet kompostownik"})
    a=s.action("chat_send",{"text":"A ile to kosztuje?"});self.assertIn("150 zł",a["answer"])
    a=s.action("chat_send",{"text":"Sprawdź to w internecie"});self.assertIn("150 zł",a["answer"])
    self.assertEqual(s.chat.last_anchor()["research_topic061"],"kompostownik")
    a=s.action("chat_send",{"text":"A co z wymiarami?"});self.assertIn("60 cm",a["answer"])
    self.assertEqual(s.chat.last_anchor()["research_topic061"],"kompostownik")
    self.assertEqual(get.call_args_list[-1].args[0],"kompostownik wymiarami")
    before=get.call_count
    a=s.action("chat_send",{"text":"A co z moim kontem?"});self.assertIn("Nie zgaduję",a["answer"]);self.assertEqual(get.call_count,before)
   mem.db.close()
 def test_single_site(self):
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def public(q):
    url="https://example.org/b" if "cena" in q else "https://example.org/a"
    return {"links":[{"url":url,"label":"Kompostownik","snippet":"STALE"},{"url":"https://example.net/foreign","label":"Wrong site"}]}
   def read(u):
    return public_web.extract(b"<title>Kompostownik</title><p>Kompostownik cena koszt wynosi 150 zl w tym syntetycznym poradniku.</p>",u)
   with patch.object(web_search,"general_html",side_effect=public) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    s.action("chat_send",{"text":"Sprawdź na stronie example.org kompostownik"})
    a=s.action("chat_send",{"text":"A ile to kosztuje?"});self.assertIn("150 zl",a["answer"])
    self.assertEqual(get.call_args_list[-1].args[0],"site:example.org kompostownik cena koszt")
    self.assertTrue(all(c.args[0].startswith("https://example.org/") for c in rd.call_args_list))
    self.assertEqual(s.chat.last_anchor()["research_site"],"example.org")
   mem.db.close()
if __name__=="__main__":unittest.main()
