import public_web
Q="Jak działa filtracja dynamiczna membranowa?"
QUERY="filtracja dynamiczna membranowa"
FOCUSED='filtracja "dynamiczna membranowa"'
URLS=["https://example.com/weak","https://example.org/relevant","https://example.net/relevant"]
SELECTED=URLS[1:]
EXPECTED="Dopytałem wyszukiwarkę dokładniejszą frazą"
PROVIDER="Publiczne wyniki DuckDuckGo (HTML, bez logowania)"
BODY=["Filtracja dynamiczna materiałów przemysłowych ma osobne zastosowania.","Filtracja dynamiczna membranowa rozdziela składniki roztworu w przykładzie testowym.","Filtracja dynamiczna membranowa wykorzystuje przepływ przy powierzchni w drugim przykładzie testowym."]
def response(q,urls):
 return {"provider":PROVIDER,"query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in urls]}
def search(q):
 assert q==QUERY,q
 return response(q,URLS[:1])
def general(q):
 assert q==FOCUSED,q
 return response(q,URLS)
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p hidden>UNVERIFIED 9999</p><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
