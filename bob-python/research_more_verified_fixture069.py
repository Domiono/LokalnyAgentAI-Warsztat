import public_web,research
Q="Jaka jest masa silnika Vega?"
QUERY=research.query(Q)
MORE="Szukaj dalej"
FOLLOW="Wedlug tych zrodel masa silnika Vega"
URLS=["https://example.com/vega-qualified069","https://example.org/vega-irrelevant069","https://example.net/vega-new069"]
BODIES=["Masa silnika Vega wynosi 5 kg w fikcyjnym przykładzie testowym.","This unrelated material contains no actual matching words.","Masa silnika Vega wynosi 7 kg w fikcyjnym przykładzie testowym."]
HELD="Nie uzyskałem nowego pasującego odczytu. Zachowuję poprzednie źródła i ich numery."
LIMIT="Wykonałem już trzy ograniczone rundy tego researchu."
def search(n,q):
 assert q==QUERY,q
 return {"query":q,"provider":"Synthetic QA","links":[{"url":URLS[i],"label":"Synthetic QA","snippet":"UNVERIFIED 99 kg"} for i in [[0],[0,1],[0,1,2]][n]]}
def html(i):
 return "<title>Synthetic QA</title><p hidden>UNVERIFIED 99 kg</p><p>"+BODIES[i]+"</p>"
def read(u):
 return public_web.extract(html(URLS.index(u)).encode(),u)
