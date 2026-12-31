import public_web
Q="Przeszukaj internet dokumentacja silnika Tau"
QUERY="dokumentacja silnika Tau"
DOC="Przeczytaj dokument Dane JSON ze zrodla S1"
BAD="Przeczytaj dokument Bledny JSON ze zrodla S1"
FOLLOW="Znajdz w dokumencie version"
POINTER="Znajdz w dokumencie /limits/maxRequests"
MISSING="Znajdz w dokumencie /limits/missing"
URL="https://example.com/tau-docs"
DOC_URL="https://example.com/tau-data.json"
BAD_URL="https://example.com/tau-bad.json"
HTML='<main><p>Dokumentacja silnika Tau zawiera fikcyjne dane publikowane do testu.</p><a href="/tau-data.json">Dane JSON</a><a href="/tau-bad.json">Bledny JSON</a></main>'
DATA='{"release":{"version":"2.5.0"},"limits":{"maxRequests":128,"ratio":0.125},"enabled":true,"secret_token":"SYNTHETIC_SECRET_SHOULD_NOT_APPEAR","contact":"fixture@example.org"}'
BAD_DATA='{"version":"1","version":"2"}'
EXPECTED="Dokument JSON"
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URL,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 if u==URL:return public_web.extract(HTML.encode(),u)
 if u==DOC_URL:return public_web.extract(DATA.encode(),u,"application/json")
 if u==BAD_URL:return public_web.extract(BAD_DATA.encode(),u,"application/json")
 raise AssertionError(u)
