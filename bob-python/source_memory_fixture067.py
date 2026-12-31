"""Public synthetic QA boundary, no live external traffic."""
import public_web
Q="Sprawdz w internecie czy Silnik Omega obsluguje format animacji QXZ"
QUERIES=["Silnik Omega obsluguje format animacji QXZ","Silnik Omega format animacji QXZ"]
URLS=["https://example.com/public-memory/manual","https://example.org/public-memory/article"]
EXPECTED="Odczytane deklaracje są sprzeczne."
ORIGINAL="Silnik Omega obsługuje format animacji QXZ."
OTHER="Silnik Omega nie obsługuje format animacji QXZ."
CHANGED="Silnik Omega opublikował nowy poradnik dotyczący innych formatów."
COUNT=0
def search(q):
 assert q in QUERIES
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic publisher","snippet":"UNVERIFIED_SNIPPET"} for u in (URLS[:1] if q==QUERIES[0] else URLS)],"query":q}
def read(u):
 global COUNT
 assert u in URLS
 if u==URLS[0]:
  COUNT+=1
  if COUNT>=4:raise OSError("synthetic unavailable")
  body=ORIGINAL if COUNT<=2 else CHANGED
 else:body=OTHER
 return public_web.extract(("<title>Synthetic QA</title><p>"+body+"</p>").encode(),u)
