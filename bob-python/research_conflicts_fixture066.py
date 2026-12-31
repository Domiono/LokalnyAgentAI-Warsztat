import public_web
Q0='Przeszukaj internet Silnik Gamma format XYZ'
QUERY='Silnik Gamma format XYZ'
Q='Czy te źródła potwierdzają, że Silnik Gamma obsługuje format XYZ?'
Q_ASCII='Czy te zrodla potwierdzaja, ze Silnik Gamma obsluguje format XYZ?'
CLAIM='Silnik Gamma obsługuje format XYZ'
URLS=['https://example.org/a','https://example.net/b','https://example.com/c']
BODY=[CLAIM+'.','Silnik Gamma nie obsługuje formatu XYZ.','Silnik Gamma może obsługiwać format XYZ w wybranych przypadkach.']
EXPECTED='Odczytane deklaracje są sprzeczne. Nie rozstrzygam, która jest prawdziwa.'
COUNTS='Odczyty: zgodne 1, przeciwne 1, wewnętrznie sprzeczne 0, nierozstrzygające 1.'
def search(q):
 assert q==QUERY,q
 return {'query':q,'provider':'Synthetic QA','links':[{'url':u,'label':q,'snippet':'UNVERIFIED 9999'} for u in URLS]}
def read(u):
 i=URLS.index(u);return public_web.extract(('<head><title>Synthetic QA</title><meta property="article:published_time" content="2026-03-0'+str(i+1)+'"></head><body><p hidden>'+CLAIM+' UNVERIFIED 9999</p><p>'+BODY[i]+'</p></body>').encode(),u)
