import public_web
Q="Sprawdz w internecie czy Silnik Alfa obsluguje format animacji XYZ"
BAD="Sprawdz w internecie czy moje konto obsluguje format XYZ"
CLAIM="Silnik Alfa obsluguje format animacji XYZ"
QUERIES=[CLAIM,"Silnik Alfa format animacji XYZ"]
URLS=["https://example.com/manual","https://example.org/article"]
READS=URLS
EXPECTED="Odczytane deklaracje są sprzeczne."
BODIES=["Silnik Alfa obsługuje format animacji XYZ.","Silnik Alfa nie obsługuje format animacji XYZ."]
def search(q):
 assert q in QUERIES
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED_SNIPPET"} for u in (URLS[:1] if q==QUERIES[0] else URLS)],"query":q}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODIES[URLS.index(u)]+"</p>").encode(),u)
