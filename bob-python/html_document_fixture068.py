import public_web
Q="Przeszukaj internet instrukcja silnika Theta"
QUERY="instrukcja silnika Theta"
DOC="Przeczytaj dokument Instrukcja HTML ze zrodla S1"
PDF="Przeczytaj dokument Instrukcja PDF ze zrodla S1"
FOLLOW="Znajdz w dokumencie warunki montazu"
MISS="Znajdz w dokumencie 99 V"
URL="https://example.com/theta-manual"
DOC_URL="https://example.com/theta-instruction.html"
BODY="Przed rozpoczęciem montażu należy odłączyć zasilanie i użyć uchwytu testowego."
SECOND="Napięcie znamionowe w fikcyjnym przykładzie wynosi 24 V."
HTML='<title>Synthetic QA</title><p>Instrukcja silnika Theta zawiera fikcyjne parametry sterowania.</p><a href="/theta-instruction.html">Instrukcja HTML</a><a href="/theta-instruction.pdf">Instrukcja PDF</a>'
DOCUMENT='<title>Fikcyjna instrukcja Theta</title><meta name="description" content="99 V"><nav><h2>Warunki montażu</h2><p>Fałszywy odczyt 99 V w nawigacji nie jest częścią instrukcji.</p></nav><main><h2>Warunki montażu</h2><p>'+BODY+'</p><h2>Parametry</h2><p>'+SECOND+'</p><div hidden><h2>Warunki montażu</h2><p>Ukryty fałszywy tekst 99 V nigdy nie stanowi dowodu.</p></div></main>'
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URL,"label":"Synthetic QA","snippet":"UNVERIFIED 99 V"}]}
def read(u):
 if u==URL:return public_web.extract(HTML.encode(),u)
 if u==DOC_URL:return public_web.extract(DOCUMENT.encode(),u)
 raise AssertionError("Unexpected URL "+u)
