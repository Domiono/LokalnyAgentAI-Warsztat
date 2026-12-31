import public_web,research
Q="Jaka jest masa silnika Vega?"
QUERY=research.query(Q)
MORE="Szukaj dalej"
BUNDLE="Podsumuj wszystkie znalezione zrodla"
CERTAIN="Co jest pewne?"
REPORT="Zapisz raport z researchu"
URLS=["https://example.com/vega-round1","https://example.org/vega-round1","https://example.net/vega-round2","https://example.edu/vega-round2"]
NUM=["Masa silnika Vega wynosi 5 kg w fikcyjnym przykładzie testowym.","Masa silnika Vega wynosi 7 kg w fikcyjnym przykładzie testowym."]
CONFLICT="Odczytane deklaracje zawierają różne wartości w tym samym dosłownym opisie."
INTRO=[[f"Masa silnika Vega jest opisana w fikcyjnej dokumentacji testowej numer {i+1}, akapit A.",f"Masa silnika Vega jest omówiona w fikcyjnej dokumentacji testowej numer {i+1}, akapit B."] for i in range(4)]
def html(i):
 body=INTRO[i]+([NUM[0]] if i==0 else [NUM[1]] if i==3 else [])
 return '<head><title>Masa silnika Vega wynosi 99 kg w fikcyjnym przykładzie testowym.</title><meta property="article:published_time" content="2025-01-02"></head><body>'+''.join("<p>"+v+"</p>" for v in body)+"<p hidden>Masa silnika Vega wynosi 99 kg w fikcyjnym przykładzie testowym.</p></body>"
def searcher():
 seen=[]
 def f(q):
  assert q==QUERY,q
  seen.append(q);assert len(seen)<=2,seen
  urls=URLS[:2] if len(seen)==1 else URLS # includes previously read addresses, must skip
  return {"query":q,"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 99 kg"} for u in urls]}
 return f,seen
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
