import public_web
Q="Przeszukaj internet filtracja membranowa"
QUERY="filtracja membranowa"
URLS=["https://example.com/a","https://example.org/b","https://example.net/c","https://example.edu/d","https://example.io/e"]
SELECTED=[URLS[0],URLS[3],URLS[4]]
EXPECTED="Powtórzone dosłowne cytaty: 2; zachowane rezerwowo: 0."
COPY="Filtracja membranowa rozdziela składniki roztworu w przykładzie testowym."
BODY=[COPY,COPY,COPY,"Filtracja membranowa wykorzystuje różne materiały membran w drugim fikcyjnym przykładzie.","Filtracja membranowa ma określone wymagania dotyczące czyszczenia w trzecim fikcyjnym przykładzie."]
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
