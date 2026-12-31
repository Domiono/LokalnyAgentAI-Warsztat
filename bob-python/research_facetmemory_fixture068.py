import public_web
Q="Przeszukaj internet silnik Epsilon"
QUERY="silnik Epsilon"
FOLLOW="A jaka jest licencja?"
MISS="A co z eksportem SVG?"
QUERY2="silnik Epsilon eksportem svg"
URLS=["https://example.com/epsilon","https://example.org/epsilon-export"]
EXPECTED="Nie wysyłałem nowego zapytania ani nie pobierałem stron ponownie."
BODY=["Silnik Epsilon służy do fikcyjnego testowania modułów renderowania.","Silnik Epsilon licencja w przykładzie testowym jest określona jako MIT.","Silnik Epsilon eksportem SVG zajmuje się fikcyjny moduł testowy."]
def search(q):
 assert q in (QUERY,QUERY2),q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URLS[0 if q==QUERY else 1],"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 html="<title>Synthetic QA</title>"+("".join("<p>"+x+"</p>" for x in BODY[:2]) if u==URLS[0] else "<p>"+BODY[2]+"</p>")
 return public_web.extract(html.encode(),u)
