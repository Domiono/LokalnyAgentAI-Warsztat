import public_web
Q='Przeszukaj internet Silnik Gamma filtracja dynamiczna'
QUERY='Silnik Gamma filtracja dynamiczna'
FOLLOW='Pokaż odczyt źródła S2'
URLS=['https://example.com/a','https://example.org/b','https://example.net/c','https://example.edu/d','https://example.io/e']
SELECTED=[URLS[3],URLS[2],URLS[4]]
EXPECTED='Kontekst sekcji: 2 spośród częściowych odczytów.'
BODY=[
 'Filtracja dynamiczna odbywa się w dodatkowym etapie obliczeń.',
 'Filtracja dynamiczna odbywa się w innej sekcji, bez wskazania tematu.',
 'Filtracja dynamiczna odbywa się w osobnym etapie obliczeń.',
 'Silnik Gamma: filtracja dynamiczna stanowi przykładowy proces testowy.',
 'Filtracja dynamiczna nie wymaga dodatkowego etapu obliczeń.'
]
HTML=[
 '<title>Silnik Gamma</title><p>'+BODY[0]+'</p>',
 '<main><section><h2>Silnik Gamma</h2></section><section><p>'+BODY[1]+'</p></section><h2 hidden>Silnik Gamma</h2><p>Inna filtracja dynamiczna ma niepotwierdzony temat.</p></main>',
 '<main><section><h2>Silnik Gamma</h2><p>'+BODY[2]+'</p></section></main>',
 '<p>'+BODY[3]+'</p>',
 '<main><h2>Silnik Gamma</h2><p>'+BODY[4]+'</p></main>'
]
def search(q):
 assert q==QUERY,q
 return {'query':q,'provider':'Synthetic QA','links':[{'url':u,'label':q,'snippet':'UNVERIFIED 9999'} for u in URLS]}
def read(u):return public_web.extract(HTML[URLS.index(u)].encode(),u)
