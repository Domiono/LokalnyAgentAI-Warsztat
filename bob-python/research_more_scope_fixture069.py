import public_web,research
Q="Jaka jest masa silnika Vega?"
QUERY=research.query(Q)
SWITCH="A w Wikipedii?"
SELECT="Przeczytaj wyniki 1"
MORE="Szukaj dalej"
GENERAL="https://example.com/vega"
URLS=["https://pl.wikipedia.org/wiki/TestVega1","https://pl.wikipedia.org/wiki/TestVega2"]
DECOY="https://pl.wikipedia.org/wiki/TestVegaIrrelevant"
TRAP="https://example.org/outside-scope"
EXPECTED="Kontynuuję w wybranym źródle: polska Wikipedia."
HELD="Nie uzyskałem nowych potwierdzonych odczytów w tym zakresie. Zachowuję poprzednie źródła."
LIMIT="Wykonałem już trzy ograniczone rundy tego researchu."
def search(q):
 assert q==QUERY,q
 return {"query":q,"provider":"Synthetic QA","links":[{"url":GENERAL,"label":"Synthetic QA","snippet":"UNVERIFIED 99 kg"}]}
def specialized(scope,q):
 assert (scope,q)==("wiki",QUERY),(scope,q)
 return {"query":q,"provider":"Wyniki tylko z polskiej Wikipedii","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 99 kg"} for u in [URLS[0],TRAP,URLS[1],DECOY]]}
def read(u):
 assert u in [GENERAL]+URLS+[DECOY],u
 html="<p>This is fictional unrelated material, not the requested body.</p>" if u==DECOY else "<p>Masa silnika Vega wynosi "+("5" if u==URLS[1] else "7")+" kg w fikcyjnym przykładzie testowym.</p>"
 return public_web.extract(html.encode(),u)
