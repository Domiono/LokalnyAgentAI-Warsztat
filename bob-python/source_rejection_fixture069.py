"""Public synthetic QA boundary, no live external traffic."""
import public_web
Q="Silnik Omega format animacji QXZ"
OTHER="Silnik Sigma format animacji QXZ"
URLS=["https://example.com/public-rejection/manual","https://example.org/public-rejection/article"]
ROWS={"example.com":"Silnik Omega obsluguje format animacji QXZ. Silnik Sigma obsluguje format animacji QXZ.","example.org":"Silnik Omega nie obsluguje format animacji QXZ. Silnik Sigma nie obsluguje format animacji QXZ."}
CALLS=[]
def search(q):
 assert q in (Q,OTHER),q
 CALLS.append(('search',q))
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic publisher","snippet":"UNVERIFIED_SNIPPET"} for u in URLS],"query":q}
def read(u):
 assert u in URLS,u;CALLS.append(('read',u))
 body=ROWS[public_web.validate(u)[0]]
 return public_web.extract(("<title>Synthetic QA</title><p>"+body+"</p>").encode(),u)
SEARCH="Przeszukaj internet "+Q
REJECT="Odrzuc zrodlo S1 dla tego pytania"
REPEAT="Ponow bez odrzuconych zrodel"
EXPLICIT=SEARCH+" bez odrzuconych zrodel"
OTHER_REPEAT="Przeszukaj internet "+OTHER+" bez odrzuconych zrodel"
CLEAR="Usun odrzucenia zrodel dla "+Q
