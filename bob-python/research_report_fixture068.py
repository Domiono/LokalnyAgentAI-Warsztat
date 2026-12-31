import public_web
Q="Przeszukaj internet silnik Rho masa"
QUERY="silnik Rho masa"
REPORT="Zapisz raport z researchu"
LIST="Zapisz liste zrodel"
URLS=["https://example.com/rho-mass","https://example.org/rho-mass","https://example.net/rho-contact"]
INTRO=["Silnik Rho masa jest opisana w pierwszej fikcyjnej dokumentacji testowej.","Silnik Rho masa jest opisana w drugiej fikcyjnej dokumentacji testowej."]
NUM=["Silnik Rho masa wynosi 5 kg w fikcyjnym przykładzie testowym.","Silnik Rho masa wynosi 7 kg w fikcyjnym przykładzie testowym."]
PRIVATE="Silnik Rho masa kontakt test@example.org jest podany w fikcyjnej dokumentacji."
DATES=["2024-01-02","2024-02-03","2024-03-04"]
LABEL="Rozpoznano sprzeczne dosłowne wartości; nie rozstrzygnięto która jest prawdziwa."
def search(q):
 assert q==QUERY,q
 return {"query":q,"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def read(u):
 i=URLS.index(u);body=('<p>'+INTRO[i]+'</p><p>'+NUM[i]+'</p>') if i<2 else '<p>'+PRIVATE+'</p>'
 return public_web.extract(('<head><meta property="article:published_time" content="'+DATES[i]+'"></head><body>'+body+'<p hidden>UNVERIFIED SECRET 99 kg</p></body>').encode(),u)
