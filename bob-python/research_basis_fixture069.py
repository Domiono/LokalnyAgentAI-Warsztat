import public_web,research
Q="Co to jest fikcyjny stop Nova?"
QUERY=research.query(Q)
ASK="Skad to wiesz?"
LATER="Wedlug tych zrodel zastosowanie fikcyjnego stopu Nova"
URLS=["https://example.com/nova-basis069","https://example.org/nova-basis069"]
BODY=["Fikcyjny stop Nova jest przykładowym materiałem opisanym w pierwszym dokumencie testowym.","Fikcyjny stop Nova został opisany jako przykładowy materiał w drugim dokumencie testowym."]
EXTRA="Zastosowanie fikcyjnego stopu Nova opisano oddzielnie w dalszym przykładowym fragmencie testowym."
EXPECTED="Podstawa poprzedniej odpowiedzi: dokładnie pokazane cytaty z rzeczywiście odczytanych źródeł."
HOLD="Nie potwierdziłem konkretnego cytatu przypisanego do źródła w tej poprzedniej odpowiedzi."
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def html(i):
 return "<title>Synthetic QA</title><p>"+BODY[i]+"</p>"+("<p>"+EXTRA+"</p>" if i==0 else "")+"<p hidden>UNVERIFIED 9999</p>"
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
