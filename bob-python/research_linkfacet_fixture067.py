import public_web
Q="Przeszukaj internet silnik Omega"
QUERY="silnik Omega"
FOLLOW="A jaka jest licencja?"
URLS=["https://example.com/omega","https://example.com/license"]
BODY=["Silnik Omega służy wyłącznie do fikcyjnego testowania modułów renderowania.","Silnik Omega licencja w tym fikcyjnym przykładzie jest określona jako MIT."]
EXPECTED="Nowe zagadnienie sprawdziłem w pasujących odnośnikach z poprzednich źródeł, bez ogólnej wyszukiwarki."
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URLS[0],"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 html="<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>"
 if u==URLS[0]:html+='<a href="/license">Licencja</a><a href="/konto">Licencja</a><a href="https://example.org/license">Licencja</a><a href="/license.pdf">Licencja PDF</a>'
 return public_web.extract(html.encode(),u)
