import public_web
Q="Co nowego w porcie Sigma?"
QUERY="porcie sigma aktualnosci"
URLS=["https://example.com/old","https://example.org/undated","https://example.net/future","https://example.edu/new","https://example.io/newer"]
SELECTED=[URLS[4],URLS[3],URLS[0]]
DATES=["2020-05-01",None,"2099-12-31","2026-10-01","2026-12-01"]
BODY=[f"W porcie Sigma znajduje się fikcyjny wariant testowy {n} z odrębnymi informacjami." for n in ("Alfa","Beta","Gamma","Delta","Epsilon")]
EXPECTED="Pierwszeństwo nowszych poprawnych deklaracji wśród pełnych dopasowań"
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def read(u):
 i=URLS.index(u);meta=f'<meta property="article:published_time" content="{DATES[i]}">' if DATES[i] else ""
 return public_web.extract(("<head><title>Synthetic QA</title>"+meta+"</head><body><p>"+BODY[i]+"</p></body>").encode(),u)
