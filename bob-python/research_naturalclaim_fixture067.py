import public_web
Q="Czy Silnik Gamma obsługuje format XYZ?"
Q_ASCII="Czy Silnik Gamma obsluguje format XYZ?"
CLAIM="Silnik Gamma obsługuje format XYZ"
QUERIES=[CLAIM,"Silnik Gamma format XYZ"]
URLS=["https://example.com/weak","https://example.org/weak","https://example.net/direct","https://example.edu/direct"]
SELECTED=URLS[2:]
EXPECTED="Odczytane deklaracje są sprzeczne."
BODY=["Silnik Gamma obsługuje format XYZ jedynie w warunkowym przykładzie testowym.","Czy Silnik Gamma obsługuje format XYZ pozostaje pytaniem w fikcyjnym poradniku.","Silnik Gamma obsługuje format XYZ.","Silnik Gamma nie obsługuje formatu XYZ."]
def search(q):
 assert q in QUERIES,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in (URLS[:2] if q==CLAIM else URLS)]}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
