import public_web
Q="Otworz https://example.com"
FOLLOW="Przeszukaj te witryne: instrukcja montazu"
BAD="Przeszukaj te witryne: moje konto"
URLS=["https://example.com/","https://example.com/instrukcja","https://example.com/pomoc","https://example.com/poradnik"]
READS=["https://example.com",*URLS[1:]]
EXPECTED="Próby odczytu: 3/5; zewnętrzna wyszukiwarka nie była użyta."
HTMLS=[
 '<title>Synthetic QA</title><p>Strona główna serwisu z przykładową dokumentacją.</p><a href="/pomoc">Pomoc</a> <a href="/instrukcja">Instrukcja montażu</a> <a href="https://example.org/sekret">Instrukcja montażu z innej domeny</a> <a href="/konto">Konto</a>',
 '<title>Instrukcja montażu</title><p>W tej sekcji znajdziesz instrukcja montażu elementów testowych.</p><a href="/poradnik">Instrukcja montażu poradnik</a>',
 '<title>Pomoc</title><p>Ogólna pomoc przy korzystaniu z publicznego serwisu.</p><a href="/instrukcja">Instrukcja montażu</a>',
 '<title>Poradnik</title><p>Przykładowa instrukcja montażu pozwala sprawdzić sposób dołączania części.</p><a href="/">Start</a>'
]
def read(u):
 idx=0 if u in (READS[0],URLS[0]) else URLS.index(u)
 return public_web.extract(HTMLS[idx].encode(),u)
