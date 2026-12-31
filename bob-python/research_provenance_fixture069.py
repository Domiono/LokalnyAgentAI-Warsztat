import public_web,research
Q="Jaka jest masa silnika Vega?"
Q2="Jaka jest masa silnika Orion?"
QUERIES=[research.query(Q),research.query(Q2)]
URLS=[f"https://example.{t}/vega-provenance069" for t in ["com","org","net","edu","io"]]
OTHER=[f"https://example.{t}/orion-provenance069" for t in ["com","org","net","edu","io"]]
BODY=["Masa silnika Vega została opisana w fikcyjnej dokumentacji pierwszego wydawcy.",
      "Masa silnika Vega jest wspomniana w drugim fikcyjnym artykule tej samej redakcji.",
      "Masa silnika Vega pojawia się w trzecim fikcyjnym materiale testowym.",
      "Masa silnika Vega wynosi 5 kg w odrębnym fikcyjnym przykładzie testowym.",
      "Masa silnika Vega wynosi 5000 g w innym fikcyjnym materiale testowym."]
OTHER_BODY=["Masa silnika Orion wynosi 5 kg w fikcyjnym przykładzie testowym.",
      "Masa silnika Orion wynosi 7 kg w fikcyjnym przykładzie testowym.",
      "Masa silnika Orion została opisana w trzecim fikcyjnym artykule testowym.",
      "Masa silnika Orion została opisana w odrębnym fikcyjnym materiale testowym.",
      "Masa silnika Orion jest opisana w następnym fikcyjnym artykule testowym."]
EXPECTED="Wspólne deklaracje pochodzenia: 2; zachowane rezerwowo: 0."
CONFLICT="Odczytane deklaracje zawierają różne wartości w tym samym dosłownym opisie."
SELECTED=[URLS[0],URLS[3],URLS[4]]
OTHER_SELECTED=[OTHER[0],OTHER[1],OTHER[3]]
READS=URLS+OTHER[:4]
def search(q):
 assert q in QUERIES,q
 urls=URLS if q==QUERIES[0] else OTHER
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 999 kg"} for u in urls]}
def html(u):
 urls,body=(URLS,BODY) if u in URLS else (OTHER,OTHER_BODY)
 i=urls.index(u)
 # First two share canonical but have different names; third shares publisher.
 publisher=["Synthetic common","Other label","Synthetic common","Distinct one","Distinct two"][i]
 canonical='<link rel="canonical" href="'+urls[0]+'">' if i in (0,1) else ""
 return '<html><head><title>Synthetic QA</title><meta property="og:site_name" content="'+publisher+'">'+canonical+'</head><body><p>'+body[i]+'</p><p hidden>UNVERIFIED 999 kg</p></body></html>'
def read(u):return public_web.extract(html(u).encode(),u)
