SRC=b'def f(x,y):\n if x < y:\n  return x + y\n return x * y\n'
EXPECTED=SRC.replace(b'x < y',b'x > y')
FILES={'f.py':SRC,'g.py':b'def f(x,y):\n return x * 1 * y * 3\n'}
STEPS=[
 ('Zapisz testy w f.py dla 1.5 i 3 wynik 4.5 oraz 2 i 2 wynik 4 oraz 4 i 1 wynik 5','Zapamiętałem testy dla'),
 ('Dopasuj wzor w f.py do zapisanych testow','Jaki powinien być wynik dla 2 i 3?'),
 ('Zapisz wynik 6 i dopasuj wzor','Jaki powinien być wynik dla -2 i -2?'),
 ('Zapisz wynik 4 i dopasuj wzor','po zmianie 5/5'),
 ('Zapisz testy w g.py dla 3 i -2 wynik -3 oraz 3 i -1 wynik 0 oraz -3 i 1 wynik 0','Zapamiętałem testy dla'),
 ('Dopasuj wzor w g.py do zapisanych testow','Jaki powinien być wynik dla 2 i 3?'),
 ('Zapisz wynik 11 i dopasuj wzor','Nie znalazłem rozstrzygającej próby'),
]
