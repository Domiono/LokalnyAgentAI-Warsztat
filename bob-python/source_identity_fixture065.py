import public_web
Q="Przeszukaj internet Silnik Delta"
FOLLOW="Czy te zrodla sa niezalezne?"
URLS=["https://example.com/article","https://example.org/copy","https://example.net/another"]
CANON="https://example.edu/original"
# Provider order remains URLS; the selected order reserves the related second
# result until the other observed publisher is retained as S2.
SELECTED=[URLS[0],URLS[2],URLS[1]]
EXPECTED="Wspólny deklarowany adres kanoniczny: [S1], [S3]"
SITE_EXPECTED="Wspólna deklarowana nazwa witryny: [S1], [S3]"
HTMLS=[
 '<html><head><title>Synthetic QA</title><link rel="canonical" href="'+CANON+'"><meta property="og:site_name" content="Gamma Media"></head><body><p>Silnik Delta posiada długi tekst testowy o publicznym urządzeniu.</p></body></html>',
 '<html><head><title>Synthetic QA</title><link rel="canonical" href="'+CANON+'"><meta property="og:site_name" content="Gamma Media"></head><body><p>Silnik Delta występuje w syntetycznym artykule przeznaczonym do testów.</p></body></html>',
 '<html><head><title>Synthetic QA</title><link rel="canonical" href="/another"><link rel="canonical" href="/different"><meta property="og:site_name" content="Inny serwis"></head><body><p>Silnik Delta jest przykładowym programem opisanym przez trzeci serwis.</p></body></html>'
]
def search(q):
 assert q=="Silnik Delta"
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED_SNIPPET"} for u in URLS],"query":q}
def read(u):
 return public_web.extract(HTMLS[URLS.index(u)].encode(),u)
