import public_web
Q="Przeszukaj internet silnik Sigma wydajnosc"
QUERY="silnik Sigma wydajnosc"
URLS=["https://example.com/sigma-one","https://example.org/sigma-two"]
BODY=["Silnik Sigma wydajność opisano w pierwszej fikcyjnej instrukcji testowej.","Silnik Sigma wydajność opisano w drugiej fikcyjnej instrukcji testowej."]
STOPPED="Zachowałem wyłącznie ukończone odczyty: 1."
RESUMED="Przywróciłem ukończone odczyty przerwanego researchu, bez internetu."
RESUME="Wroc do ostatniego wyszukiwania"
MORE="Szukaj nowych zrodel"
def search(q):
 assert q==QUERY,q
 return {"query":q,"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def read(u):
 return public_web.extract(("<p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
