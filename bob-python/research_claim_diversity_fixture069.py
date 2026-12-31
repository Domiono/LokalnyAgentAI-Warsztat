import public_web
Q="Czy Silnik Gamma obsluguje format XYZ?"
CLAIM="Silnik Gamma obsługuje format XYZ"
# Actual natural classifier may preserve ASCII submitted spelling.
Q1_ASCII="Silnik Gamma obsluguje format XYZ"
Q2="Silnik Gamma format XYZ"
URLS=["https://example.com/gamma-yes","https://example.org/gamma-mirror","https://example.net/gamma-no"]
BODY=[CLAIM+".",CLAIM+".","Silnik Gamma nie obsługuje formatu XYZ."]
EXPECTED="Odczytane deklaracje są sprzeczne."
SHARED="Deklarowane wspólne pochodzenie"
def search(q):
 assert q in (CLAIM,Q1_ASCII,Q2),q
 return {"query":q,"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def html(i):
 publisher="Fikcyjny wydawca A" if i<2 else "Fikcyjny wydawca B"
 return '<head><meta property="og:site_name" content="'+publisher+'"></head><body><p>'+BODY[i]+'</p><p hidden>UNVERIFIED 9999</p></body>'
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
FOLLOW="Czy te zrodla potwierdzaja, ze Silnik Gamma obsluguje format XYZ?"
FOLLOW_EXPECT="Odczyty: zgodne 2, przeciwne 1"
