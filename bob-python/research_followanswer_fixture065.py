import public_web
Q="Przeszukaj internet Silnik Gamma animacje"
FOLLOW="Odpowiedz na podstawie odczytanych zrodel: animacje szkieletowe"
OTHER="Wedlug tych zrodel animacje tekstury"
EXPECTED="Poniższe fragmenty zawierają wszystkie hasła z pytania."
URLS=["https://example.com/manual","https://example.org/article","https://example.net/render"]
BODIES=["Silnik Gamma pozwala czytać instrukcję animacje oraz dokumentację projektu przykładowego.","Silnik Gamma obsługuje animacje szkieletowe w przykładowym środowisku testowym.","Silnik Gamma używa animacje szkieletowe w edytorze opisanym dla przykładu."]
def search(q):
 assert q=="Silnik Gamma animacje"
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED_SNIPPET"} for u in URLS],"query":q}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODIES[URLS.index(u)]+"</p>").encode(),u)
