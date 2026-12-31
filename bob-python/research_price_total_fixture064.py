import public_web
Q="Ile kosztuje Silnik Alfa?"
Q2="Ile kosztuje Silnik Beta?"
ASK="A ile to bedzie rocznie?"
ASK6="A ile to bedzie przez 6 miesiecy?"
EXPECTED="suma wyniesie 149.88 PLN"
QUERIES=["Silnik Alfa cena koszt","Silnik Beta cena koszt"]
URLS=["https://example.com/alfa","https://example.net/alfa","https://example.com/beta","https://example.net/beta"]
def search(q):
 assert q in QUERIES
 urls=URLS[:2] if q==QUERIES[0] else URLS[2:]
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"Unverified 9999 PLN monthly"} for u in urls],"query":q}
def read(u):
 assert u in URLS
 t=["Silnik Alfa price is 12.49 PLN per month for this fictional program.","Silnik Alfa price is 12,49 PLN monthly in this synthetic example.","Silnik Beta price is 12.49 PLN monthly in this synthetic example.","Silnik Beta price is 19.99 PLN per month in this synthetic example."][URLS.index(u)]
 return public_web.extract(("<title>Synthetic QA</title><p>"+t+"</p>").encode(),u)
