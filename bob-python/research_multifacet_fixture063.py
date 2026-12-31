import public_web
Q="Porownaj w internecie Silnik Alfa i Silnik Beta pod katem licencji oraz ceny"
BAD="Porownaj w internecie moje konto i Silnik Beta pod katem licencji oraz ceny"
QUERIES=["Silnik Alfa license","Silnik Beta license","Silnik Alfa price","Silnik Beta price"]
URLS=["https://example.org/a","https://example.org/b","https://example.org/c"]
def search(q):
 assert q in QUERIES
 return {"provider":"Synthetic QA","links":[{"url":URLS[QUERIES.index(q)],"label":"Synthetic QA","snippet":"STALE"}] if q!=QUERIES[-1] else [],"query":q}
def read(u):
 assert u in URLS
 t=["Silnik Alfa license MIT allows the synthetic program for testing and modification.","Silnik Beta license Apache is available for this synthetic example program.","Silnik Alfa price is 150 units for this synthetic fictional program."][URLS.index(u)]
 return public_web.extract(("<title>Synthetic QA</title><p>"+t+"</p>").encode(),u)
EXPECTED="Potwierdzone pola porównania: 3/4"
