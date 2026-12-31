import socket,web_search,public_web
Q="Co to jest fotosynteza?"
QUERY="fotosynteza"
TECH="Co to jest Python?"
TECH_QUERY="python"
CHALLENGE="Co to jest fikcyjny stop Ionia?"
CHALLENGE_QUERY="fikcyjny stop ionia"
CHALLENGE_PAGE="https://pl.wikipedia.org/wiki/Ionia"
BODY="Fikcyjny stop Ionia opisano w przykładowym dokumencie testowym."
ERROR_NOTE="Próby publicznych wyszukiwarek: DuckDuckGo — brak adresu serwera; polska Wikipedia — brak adresu serwera."
TECH_NOTE="Próby publicznych wyszukiwarek: DuckDuckGo — limit odczytów; publiczne repozytoria GitHub — HTTP 403; polska Wikipedia — brak adresu serwera."
def general(q):
 if q==QUERY:raise socket.gaierror("DO_NOT_DISPLAY_PRIVATE_ERROR")
 if q==TECH_QUERY:raise public_web.RateLimit("DO_NOT_DISPLAY_PRIVATE_ERROR")
 if q==CHALLENGE_QUERY:return web_search.parse_html_results(b'<div class="challenge-form">captcha</div>',q)
 raise AssertionError(q)
def specialized(scope,q):
 if q==TECH_QUERY and scope=="github":raise ValueError("Publiczne źródło zwróciło HTTP 403.")
 if q==CHALLENGE_QUERY and scope=="wiki":return {"query":q,"provider":"Wyniki tylko z polskiej Wikipedii","links":[{"url":CHALLENGE_PAGE,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
 if scope=="wiki":raise socket.gaierror("DO_NOT_DISPLAY_PRIVATE_ERROR")
 raise AssertionError((scope,q))
def read(url):
 if url!=CHALLENGE_PAGE:raise AssertionError(url)
 return public_web.extract(("<p>"+BODY+"</p>").encode(),url)
STOP_Q="Co to jest git merge?"
STOP_QUERY="git merge"
