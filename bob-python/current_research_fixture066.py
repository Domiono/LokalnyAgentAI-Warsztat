import public_web
Q="Co się teraz dzieje w porcie Gdynia?"
QUERY="porcie gdynia"
Q2="Czy program Orlik nadal działa?"
QUERY2="program orlik dziala"
SEARCH=QUERY+" aktualnosci"
SEARCH2=QUERY2+" aktualny stan"
URLS=["https://example.com/port","https://example.org/port","https://example.net/program"]
EXPECTED="To pytanie dotyczy bieżącej sytuacji."
BODY=["W porcie Gdynia trwa organizacja przykładowego wydarzenia testowego.","W porcie Gdynia działa odrębna przykładowa usługa dla testu.","Program Orlik działa w fikcyjnym przykładzie testowym."]
def search(q):
 assert q in (SEARCH,SEARCH2),q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in (URLS[:2] if q==SEARCH else URLS[2:])]}
def read(u):
 i=URLS.index(u)
 head='<meta property="article:published_time" content="2020-05-01">' if i==0 else ""
 return public_web.extract(("<head><title>Synthetic QA</title>"+head+"</head><body><p>"+BODY[i]+"</p></body>").encode(),u)
