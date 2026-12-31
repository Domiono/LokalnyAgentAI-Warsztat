import public_web
Q="Czym różnią się Moduł Kappa i Moduł Lambda pod względem renderowania?"
Q_ASCII="Czym roznia sie Modul Kappa i Modul Lambda pod wzgledem renderowania?"
FOLLOW="A jaka jest licencja?"
EXPECTED="Pola z pasującym odczytem: 2/2. Liczba wyszukiwań: 1."
URLS=["https://example.com/kappa-render","https://example.org/lambda-render","https://example.net/lambda-license"]
BODY=[["Moduł Kappa renderowania: przykładowa fikcyjna deklaracja techniczna dla testu.","Moduł Kappa license MIT to fikcyjna deklaracja dla testu."],["Moduł Lambda renderowania: inna fikcyjna deklaracja techniczna dla testu."],["Moduł Lambda license Apache to fikcyjna deklaracja dla testu."]]
QUERIES=["Moduł Kappa renderowania","Moduł Lambda renderowania","Moduł Lambda license"]
def search(q):
 assert q in QUERIES,q
 u=URLS[QUERIES.index(q)]
 return {"query":q,"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p hidden>Moduł Lambda license UNVERIFIED 9999</p>"+"".join("<p>"+x+"</p>" for x in BODY[URLS.index(u)])).encode(),u)
