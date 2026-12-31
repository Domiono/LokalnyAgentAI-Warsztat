import public_web
Q="Przeszukaj internet silnik Zeta masa"
QUERY="silnik Zeta masa"
URLS=["https://example.com/zeta","https://example.org/zeta"]
FOLLOW="Czy ten artykuł "+URLS[1]+" zgadza się z poprzednimi źródłami?"
FOLLOW_ASCII="Czy ten artykul "+URLS[1]+" zgadza sie z poprzednimi zrodlami?"
EXPECTED="Nie pobierałem wcześniejszych stron ponownie."
BODY=["Silnik Zeta — masa wynosi 5 kg w fikcyjnym przykładzie testowym.","Silnik Zeta — masa wynosi 7 kg w fikcyjnym przykładzie testowym."]
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URLS[0],"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
