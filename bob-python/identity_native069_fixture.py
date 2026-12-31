"""Two exact public-boundary cases; no canonical reads or invented network responses."""
from source_identity_fixture065 import *
Q2="Przeszukaj internet Silnik Omega"
URLS2=["https://example.com/omega-identity069","https://example.org/omega-identity069"]
READS=URLS+URLS2
QUERIES=["Silnik Delta","Silnik Omega"]
CASES=[
 (Q,URLS,SELECTED,EXPECTED,SITE_EXPECTED),
 (Q2,URLS2,URLS2,"Wspólny deklarowany adres kanoniczny: [S1], [S2]","Wspólna deklarowana nazwa witryny: [S1], [S2]")]
DEFERRED="wspólna deklaracja pochodzenia, kandydat rezerwowy (bez numeru źródła)"
def html(u):
 if u in URLS:return HTMLS[URLS.index(u)]
 if u in URLS2:return HTMLS[URLS2.index(u)].replace("Silnik Delta","Silnik Omega")
 raise AssertionError(u)
def read(u):return public_web.extract(html(u).encode(),u)
def search(q):
 assert q in QUERIES,q
 urls=URLS if q==QUERIES[0] else URLS2
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED_SNIPPET"} for u in urls],"query":q}
def quotes(u):return read(u)["paragraphs"]
def check_anchor(a,selected):
 assert a["sources"]==selected,a
 assert [r["url"] for r in a["read_sources"]]==selected,a
 for row in a["read_sources"]:
  literal=quotes(row["url"])
  assert [row["excerpts"][i] for i in row["citation_indexes"]]==literal,row
