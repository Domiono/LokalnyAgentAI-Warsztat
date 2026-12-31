import public_web
Q="Jaki jest cennik wynajmu na example.com?"
BAD="Jaki jest stan mojego konta na example.com?"
ROOT="https://example.com"
URLS=[ROOT+"/",ROOT+"/cennik",ROOT+"/pomoc"]
READS=[ROOT,*URLS[1:]]
EXPECTED="Odczytałem stronę główną i sprawdziłem dostępne podstrony wyłącznie example.com."
HTMLS=[
 '<title>Synthetic QA</title><p>Przykładowy cennik wynajmu dostępny jest w osobnej sekcji testowej.</p><a href="/pomoc">Pomoc</a><a href="/cennik">Cennik wynajmu</a><a href="https://example.org/cennik">Cennik wynajmu</a><a href="/konto">Konto</a>',
 '<title>Cennik wynajmu</title><p>Cennik wynajmu w tej fikcyjnej witrynie testowej: urządzenie A kosztuje 73 zł za dobę.</p><a href="/">Start</a>',
 '<title>Pomoc</title><p hidden>Cennik wynajmu UNVERIFIED 9999</p><p>Przykładowa publiczna pomoc użytkownika, niezwiązana z wyceną urządzeń.</p>'
]
def read(u):
 idx=0 if u in (ROOT,URLS[0]) else URLS.index(u)
 return public_web.extract(HTMLS[idx].encode(),URLS[idx])
