import public_web
Q='Jak działa filtracja wody pitnej?'
QUERY='filtracja wody pitnej'
URLS=['https://example.com/a','https://example.org/b','https://example.net/c','https://example.edu/d','https://example.io/e']
EXPECTED='Pierwszeństwo pełnych dopasowań: 2; częściowe fragmenty w odpowiedzi: 1.'
SELECTED=[URLS[3],URLS[4],URLS[0]]
BODY=[
 'Filtracja przemysłowa wody technicznej służy wyłącznie procesom technologicznym.',
 'Wody powierzchniowe mogą być źródłem surowców przy produkcji przemysłowej.',
 'Wykonano filtracja powietrza w laboratorium na potrzeby osobnego badania.',
 'Filtracja wody pitnej usuwa zawiesiny na odpowiednich warstwach filtracyjnych.',
 'Filtracja wody pitnej wymaga regularnego sprawdzania stanu wkładu filtracyjnego.'
]
def search(q):
 assert q==QUERY,q
 return {'provider':'Synthetic QA','query':q,'links':[{'url':u,'label':QUERY,'snippet':'UNVERIFIED 9999'} for u in URLS]}
def read(u):
 return public_web.extract(('<title>'+QUERY+'</title><p hidden>Filtracja wody pitnej UNVERIFIED 9999</p><p>'+BODY[URLS.index(u)]+'</p>').encode(),u)
