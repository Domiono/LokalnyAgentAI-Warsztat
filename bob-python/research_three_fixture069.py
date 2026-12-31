import public_web
Q="Porownaj Silnik Alfa, Silnik Beta oraz Silnik Gamma pod katem licencji"
FOLLOW="A co z eksportem SVG?"
URLS=["https://example.com/three-shared","https://example.org/gamma-license","https://example.net/beta-export","https://example.edu/gamma-export"]
QUERIES=["Silnik Alfa license","Silnik Gamma license","Silnik Beta eksportem svg","Silnik Gamma eksportem svg"]
BODY=[["Silnik Alfa license MIT to fikcyjna deklaracja dokumentacji testowej.","Silnik Beta license Apache to fikcyjna deklaracja dokumentacji testowej.","Silnik Alfa eksport SVG to fikcyjna deklaracja dokumentacji testowej."],
      ["This is fictional unrelated material, not the requested body."],
      ["Silnik Beta eksport SVG to druga fikcyjna deklaracja dokumentacji testowej."],
      ["Silnik Gamma eksport SVG to trzecia fikcyjna deklaracja dokumentacji testowej."]]
EXPECTED="Pola z pasującym odczytem: 2/3. Liczba wyszukiwań: 2."
NEXT="Pola z pasującym odczytem: 3/3. Liczba wyszukiwań: 2."
def search(q):
 assert q in QUERIES,q
 u=URLS[QUERIES.index(q)]
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def html(i):
 return "<title>Silnik Gamma license UNVERIFIED 9999</title><p hidden>Silnik Gamma license UNVERIFIED 9999</p>"+''.join("<p>"+x+"</p>" for x in BODY[i])
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
