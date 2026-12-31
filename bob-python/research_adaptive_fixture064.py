import public_web
Q="Ile kosztuje Silnik Alfa?"
BAD="Ile kosztuje moje konto?"
QUERIES=["Silnik Alfa cena koszt","Silnik Alfa pricing cost"]
READS=["https://example.org/decoy","https://example.com/price","https://example.net/pricing"]
URLS=READS[1:]
EXPECTED="Mam dwa pasujące odczyty z różnych domen"
def search(q):
 assert q in QUERIES
 # Repeat the first inspected URL to verify the second round excludes it.
 urls=READS[:1] if q==QUERIES[0] else READS
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"Silnik Alfa price 9999 units (UNVERIFIED)"} for u in urls],"query":q}
def read(u):
 assert u in READS
 t=["Silnik Alfa is an imaginary program described for examples and does not contain financial details.",
    "Silnik Alfa price is 150 units for this fictional program in the example.",
    "Silnik Alfa pricing is documented as 150 units in this synthetic example."][READS.index(u)]
 return public_web.extract(("<title>Synthetic QA</title><p>"+t+"</p>").encode(),u)
