import unittest
from research_more054 import anchor
from research_bundle054 import combine,requested
from source_links053 import verified
from research_source052 import result
class Bundle(unittest.TestCase):
 def test_bundle(self):
  a="https://example.org/a";b="https://example.net/b";c="https://example.edu/c";d="https://example.com/d"
  def source(url,text):return {"kind":"web","url":url,"excerpts":[text],"read_at_epoch_ms":1700000000000}
  one=anchor("fotosynteza",[a,b],[source(a,"Fotosynteza a"),source(b,"Fotosynteza b")])
  two=anchor("fotosynteza",[c,d],[source(c,"Fotosynteza c"),source(d,"Fotosynteza d")],[a,b],2,one["research_all"])
  text,all_sources=combine(two)
  self.assertIn("4 źródeł",text);self.assertEqual(verified(all_sources),[(1,a),(2,b),(3,c),(4,d)])
  self.assertIn("Fotosynteza d",result(all_sources,4,""))
  self.assertIn("Bez ponownego wyszukiwania",text)
 def test_held(self):
  self.assertTrue(requested("Podsumuj wszystkie znalezione źródła"));self.assertFalse(requested("Podsumuj projekt"))
  self.assertIsNone(combine({"kind":"project_read"})[1])
  text,kept=combine({"kind":"research","research_query":"fotosynteza","research_all":[{"kind":"web","url":"https://example.org/login","excerpts":["x"]}]})
  self.assertIn("Nie ma potwierdzonych",text)
