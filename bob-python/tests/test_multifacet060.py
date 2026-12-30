"""Public synthetic documents; no business or private data."""
import tempfile,unittest
from unittest.mock import patch
import gui,public_web,web_search,research,research_audit059,research_bundle054,site_research055
from agent import Workspace,Memory
Q="Ile kosztuje doba wynajmu szlifierki FG-250, jaka jest kaucja i ile kosztuje zużycie tarczy do betonu?"
REQ="Sprawdź na stronie example.org, "+Q
OLD="Kaucja 500 zł, zużycie tarczy 40 zł za 0,5 mm."
LEGACY="https://example.org/stara-oferta"
FINAL="https://example.org/nowa-oferta"
PRICE="Doba wynajmu szlifierki FG-250 kosztuje 150 zł."
DEPOSIT="Kaucja za szlifierkę FG-250 wynosi 800 zł."
WEAR="Zużycie tarczy do betonu: 50 zł za każde rozpoczęte 0,5 mm."
VACUUM="Odkurzacz przemysłowy kosztuje dodatkowo 40 zł za dobę."
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected local inference")
def result(q):
 return {"links":[{"url":LEGACY,"label":"Stary wynik","snippet":OLD},{"url":"https://example.net/nieautoryzowana","label":"Inna domena"}],"provider":"synthetic"}
def page(rows, url=FINAL):
 return public_web.extract(("<html><main>"+"".join("<p>"+r+"</p>" for r in rows)+"</main></html>").encode(),url)
class MultiFacet060(unittest.TestCase):
 def test_three_facets_and_real_chat_route(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"general_html",side_effect=result) as search, patch.object(public_web,"read_url",return_value=page([PRICE,DEPOSIT,WEAR,VACUUM])) as read:
    r=state.action("chat_send",{"text":REQ});last=r["history"][-1]
    text=last.get("text",last.get("content",""))
    self.assertTrue(all(x in text for x in (PRICE,DEPOSIT,WEAR)))
    self.assertNotIn(VACUUM,text);self.assertNotIn(OLD,text)
    self.assertEqual(last["sources"],[FINAL]);read.assert_called_once_with(LEGACY)
    self.assertTrue(search.call_args.args[0].startswith("site:example.org "))
   mem.db.close()
 def test_all_three_quotes_are_literal_and_bundle_preserves(self):
  out,links,rows=research.run(Q,Q,search=lambda _:{"links":[{"url":LEGACY,"snippet":OLD}]},reader=lambda _:page([PRICE,DEPOSIT,WEAR,VACUUM]))
  self.assertEqual(links,[FINAL])
  self.assertEqual(research_audit059.quoted(rows[0]),[PRICE,DEPOSIT,WEAR])
  saved=research_bundle054.saved_rows(rows,Q)
  self.assertEqual(research_audit059.quoted(saved[0]),[PRICE,DEPOSIT,WEAR])
 def test_missing_field_does_not_promote_generic_cost_or_preview(self):
  out,links,rows=research.run(Q,Q,search=lambda _:{"links":[{"url":LEGACY,"snippet":OLD}]},reader=lambda _:page([PRICE,DEPOSIT,VACUUM]))
  self.assertIn(PRICE,out);self.assertIn(DEPOSIT,out);self.assertNotIn(VACUUM,out);self.assertNotIn("500 zł",out);self.assertNotIn("40 zł",out)
  self.assertEqual(research_audit059.quoted(rows[0]),[PRICE,DEPOSIT])
 def test_unavailable_and_query_url_refused(self):
  def read(_):raise OSError("offline")
  out,links,rows=research.run(Q,Q,search=lambda _:{"links":[{"url":LEGACY,"snippet":OLD}]},reader=read)
  self.assertIn("Nie potwierdzam odpowiedzi",out);self.assertNotIn("500 zł",out);self.assertEqual((links,rows),([],[]))
  with patch.object(public_web,"read_url",side_effect=AssertionError("query URL fetched")):
   out,links,rows=research.run(Q,Q,search=lambda _:{"links":[{"url":LEGACY+"?id=test","snippet":OLD}]})
   self.assertEqual((links,rows),([],[]))
 def test_scope_and_normal_conjunction(self):
  self.assertEqual(site_research055.request(REQ),("example.org",Q.rstrip("?")))
  self.assertEqual(site_research055.request("Sprawdź na stronie example.org: cennik"),("example.org","cennik"))
  self.assertEqual(site_research055.request("Sprawdź na stronie example.org, token"),("",""))
  self.assertEqual(site_research055.request("Sprawdź na stronie example.org, example.net"),("",""))
  self.assertIsNone(research._facets("format obrazu i tekstury",[PRICE,DEPOSIT]))
