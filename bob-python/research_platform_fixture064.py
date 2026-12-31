import public_web
Q="Czy Silnik Alfa dziala na Androidzie?"
FOLLOW="A na Windowsie?"
BAD="Czy moj projekt dziala na Androidzie?"
EXPECTED="deklarują obsługę tego systemu"
QUERIES=["Silnik Alfa Android obsluga systemu","Silnik Alfa Android supported platforms","Silnik Alfa Windows obsluga systemu"]
URLS=["https://example.org/decoy","https://example.com/android","https://example.net/android","https://example.com/windows","https://example.net/windows"]
def search(q):
 assert q in QUERIES
 ids=[0] if q==QUERIES[0] else [0,1,2] if q==QUERIES[1] else [3,4]
 return {"provider":"Synthetic QA","links":[{"url":URLS[i],"label":"Synthetic QA","snippet":"Silnik Alfa supports Android. UNVERIFIED"} for i in ids],"query":q}
def read(u):
 assert u in URLS
 t=["The webpage about Silnik Alfa mentions Android but does not state that the program runs on this system.","Silnik Alfa supports Android. Synthetic documentation also contains an unrelated example.","Silnik Alfa is available on Android. Synthetic documentation describes a fictional product.","Silnik Alfa supports Windows. Synthetic documentation describes a fictional product.","Silnik Alfa does not support Windows. Synthetic documentation describes a fictional product."][URLS.index(u)]
 return public_web.extract(("<title>Synthetic QA</title><p>"+t+"</p>").encode(),u)
