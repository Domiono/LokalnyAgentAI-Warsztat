import public_web
Q="Przeszukaj internet GammaRT śledzenie promieni"
Q_ASCII="Przeszukaj internet GammaRT sledzenie promieni"
QUERY="GammaRT śledzenie promieni"
FOCUSED="GammaRT ray tracing"
URLS=["https://example.com/bilingualweak","https://example.org/ray","https://example.net/ray"]
SELECTED=URLS[1:]
EXPECTED="Druga próba w języku angielskim, wyłącznie znane odpowiedniki"
PROVIDER="Publiczne wyniki DuckDuckGo (HTML, bez logowania)"
BODY=["GammaRT to fikcyjny przykładowy moduł testowy o innej funkcji.","GammaRT ray tracing uses a fictional rendering example for this test.","GammaRT ray tracing is described in an independent synthetic test paragraph."]
def response(q,urls):
 return {"provider":PROVIDER,"query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in urls]}
def search(q):
 assert q==QUERY,q
 return response(q,URLS[:1])
def general(q):
 assert q==FOCUSED,q
 return response(q,URLS)
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
