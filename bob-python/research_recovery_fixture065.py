import public_web
Q="Co to jest fikcyjny metal Gamma?"
QUERY="fikcyjny metal gamma"
DECOY="https://example.com/decoy"
URL="https://pl.wikipedia.org/wiki/Gamma"
READS=[DECOY,URL]
EXPECTED="Sprawdziłem dodatkowo tylko publiczny zakres: polskiej Wikipedii."
def search(q):
 assert q==QUERY,q
 return {"provider":"Publiczne wyniki DuckDuckGo (HTML, bez logowania)","links":[{"url":DECOY,"label":"Synthetic QA","snippet":"fikcyjny metal gamma"}],"query":q}
def specialized(scope,q):
 assert scope=="wiki" and q==QUERY,(scope,q)
 return {"provider":"Wyniki tylko z polskiej Wikipedii","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED_SNIPPET"} for u in (DECOY,URL)],"query":q}
def read(u):
 html="<title>Synthetic QA</title><p>"+("To nie jest informacja na temat poszukiwanej substancji." if u==DECOY else "Fikcyjny metal Gamma to przykładowa substancja wymyślona wyłącznie do testu.")+"</p>"
 return public_web.extract(html.encode(),u)
