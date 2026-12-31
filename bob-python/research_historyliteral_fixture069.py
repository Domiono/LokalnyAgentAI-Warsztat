import public_web
URLS=["https://example.com/history-cold069","https://example.org/history-exact069"]
Q='Znajdz na tej stronie "warm cache"'
H='Przeszukaj zapisane strony "warm cache"'
MISSING='Przeszukaj zapisane strony "cache cold"'
BAD='Znajdz na tej stronie "warm cache'
GOOD="The warm cache contains a verified synthetic example paragraph for this fixture."
REVERSE="A cache warm setting describes a reversed example with different semantics."
SPLIT="Warm air and cache storage are separate concepts in this example."
METADATA="The warm cache metadata-only assertion must never count as a body paragraph."
OTHER="The cold cache contains a different verified synthetic example paragraph."
SUCCESS="Dokładne wyrażenie w rzeczywiście zapisanej treści"
HOLD="Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści"
MALFORMED="Nieprawidłowe cudzysłowy"
def html(i):
    body=[REVERSE,SPLIT,OTHER] if i==0 else [GOOD,REVERSE,SPLIT]
    return '<title>'+METADATA+'</title><meta name="description" content="'+METADATA+'"><main>'+''.join('<p>'+x+'</p>' for x in body)+'<p hidden>UNVERIFIED warm cache</p></main>'
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
