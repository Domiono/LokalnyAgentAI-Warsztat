import public_web
A='https://example.org/a';B='https://example.org/b';BAD='https://example.org/fail';C='https://example.org/c';URLS=[A,B,BAD,C]
QUERY='publiczny test'
TITLE_A='Synthetic page Alpha';TITLE_B='Synthetic page Beta';TITLE_C='Synthetic page Gamma'
BODY_A='Tekst strony Alpha zawiera przykładową instrukcję odczytu.'
BODY_B='Tekst strony Beta zawiera przykładową instrukcję historii.'
BODY_C='Tekst strony Gamma zawiera przykładową instrukcję nawigacji.'
def html(u):
 return {A:f'<title>{TITLE_A}</title><p>{BODY_A}</p><a href="/b">Czytaj Beta</a><a href="/c">Czytaj Gamma</a><a href="https://private.example.net/account">Prywatny</a>',B:f'<title>{TITLE_B}</title><p>{BODY_B}</p><a href="/fail">Nieudany odczyt</a>',C:f'<title>{TITLE_C}</title><p>{BODY_C}</p>'}[u]
def read(u):
 if u==BAD:raise public_web.HttpError(404)
 return public_web.extract(html(u).encode(),u)
def search(q):
 assert q==QUERY,q
 return {'query':q,'provider':'Synthetic QA','links':[{'label':'Alpha','url':A,'snippet':'Niezweryfikowany wynik'}]}
