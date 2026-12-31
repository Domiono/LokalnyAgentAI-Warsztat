import public_web
Q='Porównaj w internecie Inkscape i Krita pod kątem licencji oraz eksportu SVG'
Q_NATURAL='Czym różnią się Inkscape i Krita pod względem licencji i eksportu SVG?'
QUERIES=['Inkscape license','Krita eksportu SVG']
URLS=['https://example.org/shared','https://example.net/export']
EXPECTED='Pola z pasującym odczytem: 4/4. Liczba wyszukiwań: 2.'
BODY=[['Inkscape license jest przykładową fikcyjną deklaracją tylko do sprawdzenia mechanizmu.',
       'Krita license jest inną przykładową fikcyjną deklaracją tylko do sprawdzenia mechanizmu.',
       'Inkscape eksport SVG to hipotetyczny opis operacji wyłącznie w teście.'],
      ['Krita eksport SVG to hipotetyczny opis innej operacji wyłącznie w teście.']]
def search(q):
 assert q in QUERIES,q
 # Repeat previously captured source on second query; it must not be fetched again.
 urls=URLS[:1] if q==QUERIES[0] else URLS
 return {'provider':'Synthetic QA','query':q,'links':[{'url':u,'label':q,'snippet':'UNVERIFIED 9999'} for u in urls]}
def read(u):
 return public_web.extract(('<title>Synthetic QA</title><p hidden>Krita eksport SVG UNVERIFIED 9999</p>'+''.join('<p>'+x+'</p>' for x in BODY[URLS.index(u)])).encode(),u)
