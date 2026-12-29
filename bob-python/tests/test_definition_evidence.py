import unittest
import definition_evidence as d
import public_web,research
class TestDefinitionEvidence(unittest.TestCase):
 def test_exact_title_and_complete_body(self):
  q="Co to jest fotosynteza?"
  row="Fotosynteza (gr. światło) – proces, w którym rośliny wytwarzają związki organiczne dzięki energii światła. Dalsza informacja."
  first=row.split(". Dalsza")[0]+"."
  self.assertEqual(d.select(q,"Fotosynteza – Wikipedia",[row]),first)
  self.assertEqual(d.select(q,"Fotosynteza CAM – Wikipedia",[row]),"")
  self.assertEqual(d.select(q,"Fotosynteza – Wikipedia",["Fotosynteza CAM – specyficzny wariant fotochemicznego procesu w roślinach."]), "")
  self.assertEqual(d.select(q,"Fotosynteza – Wikipedia",["Fotosynteza – proces, w którym rośliny wytwarzają związki organiczne dzięki energii światła"]), "")
  self.assertEqual(d.select("Jak działa fotosynteza?", "Fotosynteza – Wikipedia",[row]),"")
 def test_visible_alias_and_reference(self):
  g="Grawitacja , ciążenie powszechne [ 1 ] – zjawisko fizyczne polegające na wzajemnym przyciąganiu się wszystkich ciał [ 1 ] – wszelkich mas i innych postaci energii ."
  self.assertEqual(d.select("Co to jest grawitacja?","Grawitacja – Wikipedia",[g+" Dalsze zdanie."]),g)
  self.assertEqual(d.select("Co to jest grawitacja?","Grawitacja kwantowa – Wikipedia",[g]),"")
 def test_actual_reader_not_snippet(self):
  url="https://example.org/a"
  row="Fotosynteza – proces, w którym rośliny przekształcają energię światła na energię chemiczną."
  html=("<title>Fotosynteza – Example</title><p>"+row+" Dodatkowe zdanie.</p>").encode()
  ans,links,s=research.run("Co to jest fotosynteza?","fotosynteza",search=lambda q:{"links":[{"url":url,"snippet":"FALSE"}]},reader=lambda u:public_web.extract(html,u))
  self.assertIn("Krótka definicja",ans)
  self.assertIn(row,ans)
  self.assertNotIn("FALSE",ans)
  self.assertIn(row,s[0]["excerpts"])
