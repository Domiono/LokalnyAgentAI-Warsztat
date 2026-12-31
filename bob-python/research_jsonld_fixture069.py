import json,public_web
Q="Przeszukaj internet Silnik Nova dokumentacja"
FOLLOW="Pokaz daty zrodel"
QUERY="Silnik Nova dokumentacja"
URLS=["https://example.com/nova-news069","https://example.org/nova-news069"]
BODIES=["Silnik Nova dokumentacja wyjaśnia fikcyjny format danych w publicznym artykule testowym.","Silnik Nova dokumentacja opisuje fikcyjny interfejs edytora w drugim artykule testowym."]
EXPECTED="Publikacja: 2025-03-01 (deklaracja strony; JSON-LD)"
def node(url,day,updated=None):
 return {"@type":"NewsArticle","mainEntityOfPage":{"@type":"WebPage","@id":url},"datePublished":day,**({"dateModified":updated} if updated else {}),"description":"UNVERIFIED SCRIPT BODY"}
def script(obj,attrs=""):
 return '<script type="application/ld+json" '+attrs+'>'+json.dumps(obj,ensure_ascii=True)+'</script>'
def html(i):
 if i==0:
  graph={"@context":"https://schema.org","@graph":[node(URLS[1],"2099-12-31"),node(URLS[0],"2025-03-01","2025-04-02")]}
  decl=script(graph)+script({"@context":"https://schema.org",**node(URLS[0],"2098-01-01")},"hidden")
 else:
  graph={"@context":"https://schema.org",**node(URLS[1],"2025-02-01")}
  decl='<meta property="article:published_time" content="2025-01-01">'+script(graph)
 bad='{"@context":"https://schema.org","@type":"Article","url":"'+URLS[i]+'","datePublished":"2097-01-01","datePublished":"2096-01-01"}'
 return "<html><head><title>Synthetic QA</title>"+decl+'<script type="application/ld+json">'+bad+"</script></head><body><p>"+BODIES[i]+"</p>"+script({"@context":"https://schema.org",**node(URLS[i],"2095-01-01")})+"</body></html>"
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 2094-01-01"} for u in URLS]}
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
