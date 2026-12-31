import public_web
Q="Porownaj w internecie Silnik Alfa i Silnik Beta pod katem wymagan sprzetowych"
ASK="Ktory wymaga wiecej RAM i o ile"
QUERIES=["Silnik Alfa system requirements","Silnik Beta system requirements"]
URLS=["https://example.org/a","https://example.org/b"]
def search(q):
 assert q in QUERIES
 return {"provider":"Synthetic QA","links":[{"url":URLS[QUERIES.index(q)],"label":"Synthetic QA","snippet":"STALE"}],"query":q}
def read(u):
 assert u in URLS
 t=["Silnik Alfa system requirements: minimum RAM: 4 GB for the synthetic program.","Silnik Beta system requirements: minimum RAM: 8 GB for the synthetic program."][URLS.index(u)]
 return public_web.extract(("<title>Synthetic QA</title><p>"+t+"</p>").encode(),u)
EXPECTED="Różnica minimum RAM: 4 GB"
