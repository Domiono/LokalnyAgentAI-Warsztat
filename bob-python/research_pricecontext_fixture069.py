import public_web
Q="Ile kosztuje Silnik Orion?"
Q2="Ile kosztuje Silnik Atlas?"
ASK="A ile to bedzie rocznie?"
QUERIES=["Silnik Orion cena koszt","Silnik Atlas cena koszt"]
URLS=["https://example.com/orion-price069","https://example.org/orion-price069","https://example.com/atlas-price069","https://example.org/atlas-price069"]
FIRST="Silnik Orion price is 12.49 PLN per month for this fictional program with access to the editor components described in this example for general practice excluding VAT."
SECOND="Silnik Orion pricing is documented as 12,49 PLN monthly in this synthetic example."
ALT="Silnik Orion price is 19.99 PLN per month for a second fictional plan."
GOOD=["Silnik Atlas price is 12.49 PLN per month for this fictional program.","Silnik Atlas price is 12,49 PLN monthly in this synthetic example."]
BODIES=[[FIRST],[SECOND,ALT],[GOOD[0]],[GOOD[1]]]
HELD="Odczyty zawierają niejednoznaczne lub różne ceny miesięczne."
def search(q):
 assert q in QUERIES,q
 urls=URLS[:2] if q==QUERIES[0] else URLS[2:]
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999 PLN monthly"} for u in urls]}
def html(i):
 return "<title>Synthetic QA</title><p hidden>UNVERIFIED 9999 PLN monthly</p>"+''.join("<p>"+x+"</p>" for x in BODIES[i])
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
