import public_web
Q="Przeszukaj internet Silnik Beta"
FOLLOW="Pokaz daty zrodel"
URLS=["https://example.com/manual","https://example.org/article"]
EXPECTED="Publikacja: 2026-03-01 (deklaracja strony)"
HTMLS=[
 '<html><head><title>Synthetic QA</title><meta property="article:published_time" content="2026-03-01T22:30:45+01:00"><meta name="dateModified" content="2026-04-02"></head><body><p>Silnik Beta posiada przykładową dokumentację w publicznym serwisie testowym.</p><meta property="article:published_time" content="2030-01-01"></body></html>',
 '<html><head><title>Synthetic QA</title><meta property="article:published_time" content="2026-01-01"><meta itemprop="datePublished" content="2026-01-02"><meta name="dateModified" content="2026-02-31"></head><body><p>Silnik Beta jest programem opisanym w długim artykule testowym.</p></body></html>'
]
def search(q):
 assert q=="Silnik Beta",q
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"2030-12-31 UNVERIFIED"} for u in URLS],"query":q}
def read(u):
 assert u in URLS
 return public_web.extract(HTMLS[URLS.index(u)].encode(),u)
