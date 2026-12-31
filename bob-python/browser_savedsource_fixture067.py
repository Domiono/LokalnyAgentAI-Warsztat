import public_web
Q="Przeszukaj internet silnik Sigma"
QUERY="silnik Sigma"
URL="https://example.com/sigma"
BODY="Silnik Sigma służy wyłącznie do przykładowego testowania zapisanych odczytów."
EXPECTED="Zachowany odczyt źródła S1:"
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URL,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 assert u==URL,u
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY+"</p><a href='/manual'>Instrukcja</a>").encode(),u)
