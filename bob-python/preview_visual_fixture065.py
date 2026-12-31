import public_web
Q="Zbadaj w internecie Silnik Theta: cienie dynamiczne; animacje szkieletowe; eksport terenu"
FACETS=["cienie dynamiczne","animacje szkieletowe","eksport terenu"]
QUERIES=["Silnik Theta "+f for f in FACETS]
READS=["https://example.com/a1","https://example.org/a2","https://example.net/b1","https://example.edu/b2","https://example.io/c1","https://example.co/c2"]
EXPECTED="Zagadnienia z pasującym tekstem: 3/3"
def html(i):
 return "<title>Odczyt "+str(i+1)+"</title><p>Silnik Theta "+FACETS[i//2]+" to przykładowe zagadnienie z publicznej dokumentacji testowej.</p>"
def search(q):
 i=QUERIES.index(q);return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED_SNIPPET"} for u in READS[2*i:2*i+2]],"query":q}
def read(u):
 return public_web.extract(html(READS.index(u)).encode(),u)
