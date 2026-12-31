import public_web
Q='Co to jest "warm cache"?'
QUERY='"warm cache"'
FOLLOW='Wedlug tych zrodel "warm cache"'
BADFOLLOW='Wedlug tych zrodel "cache warm"'
Q2='Przeszukaj internet "zolty silnik"'
QUERY2='"zolty silnik"'
URLS=["https://example.com/phrase-reversed069","https://example.org/phrase-exact069","https://example.net/phrase-split069"]
BODY=["Cache warm opisuje fikcyjny, ale odmienny termin techniczny w tym publicznym materiale.","Warm cache jest opisanym w fikcyjnym publicznym dokumencie terminem technicznym.","Warm oraz inny termin cache są rozdzielone w fikcyjnej dokumentacji."]
EXACT=BODY[1]
ACCENT="Żółty silnik jest fikcyjnym opisem różnego zapisu w tym artykule testowym."
def search(q):
 assert q in (QUERY,QUERY2),q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED warm cache zolty silnik"} for u in URLS]}
def html(i):
 return "<title>Synthetic QA</title><p>"+BODY[i]+"</p>"+("<p>"+ACCENT+"</p>" if i==0 else "")+"<p hidden>UNVERIFIED warm cache zolty silnik</p>"
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
