from research_linkfacet_fixture067 import Q,QUERY,FOLLOW,URLS,BODY,EXPECTED
import public_web
CONTEXT="Warunki prawne i tekst licencji opisano w osobnym dokumencie: pełna licencja projektu."
TRAP="https://example.com/hidden-license"
NAV="<nav>"+''.join(f'<a href="/nav{i}">Nawigacja {i}</a>' for i in range(65))+"</nav>"
HTML=[NAV+'<main><p>'+BODY[0]+'</p><p>Warunki prawne i tekst licencji opisano w osobnym dokumencie: <a href="/license">pełna licencja projektu</a>.</p><p hidden>Ukryta licencja: <a href="/hidden-license">pełna licencja projektu</a>.</p><p>Nieprawidłowy odnośnik do licencji: <a href="/konto">licencja</a>.</p><p>Nieprawidłowy odnośnik do licencji: <a href="/license?token=test">licencja</a>.</p><p>Nieprawidłowy odnośnik do licencji: <a href="/license.pdf">licencja</a>.</p></main>',"<title>Synthetic QA</title><p>"+BODY[1]+"</p>"]
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URLS[0],"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 assert u in URLS,u
 return public_web.extract(HTML[URLS.index(u)].encode(),u)
