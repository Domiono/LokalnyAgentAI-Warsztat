import public_web
Q="Przeszukaj internet fotosynteza"
QUERY="fotosynteza"
FOLLOW="Poszukaj niezaleznych zrodel"
URLS=["https://pl.wikipedia.org/wiki/TestFotosynteza1","https://pl.wikipedia.org/wiki/TestFotosynteza2"]
REFS=["https://example.com/foto-study","https://example.org/foto-report"]
TRAP="https://example.net/trap"
BASE=["Fotosynteza zachodzi w fikcyjnym przykładzie testowym i wykorzystuje światło.","Fotosynteza ma drugi przykładowy opis w fikcyjnej encyklopedii testowej."]
CONTEXT=["Fotosynteza: źródło badanie fotosyntezy opisuje dane testowe.","Fotosynteza: publikacja raport fotosyntezy przedstawia przykładowe dane."]
ALT=[BASE[0],"Fotosynteza została opisana w fikcyjnym raporcie drugiego wydawcy."]
# More than 60 links before real references. Do not lose body refs at the visual nav cap.
NAV="<nav>"+''.join(f'<a href="/wiki/nav{i}">Nawigacja {i}</a>' for i in range(65))+'<p>Źródło <a href="'+TRAP+'">fotosynteza fałszywy odnośnik</a></p></nav>'
META='<head><meta property="og:site_name" content="Fikcyjna encyklopedia"></head>'
HTML=[META+NAV+'<main><p>'+BASE[0]+'</p><p>Fotosynteza: źródło <cite><a href="'+REFS[0]+'">badanie fotosyntezy</a></cite> opisuje dane testowe.</p><p hidden>Źródło <a href="'+TRAP+'">fotosynteza ukryta</a></p><p>Fotosynteza: źródło <a href="https://example.net/trap?token=forbidden">fałszywa reklama</a> nie jest bezpiecznym odnośnikiem.</p></main>',
META+'<main><p>'+BASE[1]+'</p><p>Fotosynteza: publikacja <cite><a href="'+REFS[1]+'">raport fotosyntezy</a></cite> przedstawia przykładowe dane.</p></main>']
ALT_HTML=[META+'<p>'+ALT[0]+'</p>','<head><meta property="og:site_name" content="Inny fikcyjny wydawca"></head><p>'+ALT[1]+'</p>']
EXPECTED="Powtórzony tekst ze źródeł [S1]. Nie liczę go jako niezależne potwierdzenie."
DISTINCT="Inna domena z pasującym tekstem; niezależność wydawcy niepotwierdzona."
def search(q):
 assert q==QUERY,q
 return {"query":q,"provider":"Wyszukiwanie ogólne niedostępne. Wyniki tylko z polskiej Wikipedii","scope":"wiki","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def read(u):
 html=HTML[URLS.index(u)] if u in URLS else ALT_HTML[REFS.index(u)]
 return public_web.extract(html.encode(),u)
