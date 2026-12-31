import public_web
Q="Przeszukaj internet instrukcja silnika Gamma"
QUERY="instrukcja silnika Gamma"
DOC="Przeczytaj dokument Instrukcja TXT ze źródła S1"
PDF="Przeczytaj dokument Instrukcja PDF ze źródła S1"
FOLLOW="Znajdź w dokumencie napięcie"
URL="https://example.com/manual"
TXT="https://example.com/manual.txt"
READS=[URL,TXT]
EXPECTED="Dokument wskazany w źródle S1."
TEXT="Instrukcja testowa silnika Gamma\r\n\r\nNapięcie znamionowe w fikcyjnym przykładzie wynosi 24 V.\r\nWiersz czwarty jest osobnym fragmentem instrukcji.\r\n"
HTML='<title>Synthetic QA</title><p>Instrukcja silnika Gamma zawiera przykładowe parametry i sposób montażu.</p><a href="/manual.txt">Instrukcja TXT</a><a href="/manual.pdf">Instrukcja PDF</a>'
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URL,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 if u==URL:return public_web.extract(HTML.encode(),u)
 if u==TXT:return public_web.extract(TEXT.encode(),u,"text/plain; charset=utf-8")
 raise AssertionError("Unexpected URL "+u)
