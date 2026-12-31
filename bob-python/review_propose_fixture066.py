FILES={"Broken.json":b'{"n":1,}',"Same.json":b'{"n":1,"n":1}',"Mean.py":b"def mean(a,b):\n    return a+b/2\n","Ambiguous.json":b'{"n":1,"n":2}',"Good.py":b"def price(a,b):\n    return a*b\n"}
CASES=[
 ("Najpierw sprawdź plik Broken.json, potem zaproponuj poprawkę","Broken.json","Usuwam wyłącznie końcowe przecinki",b'{"n":1}'),
 ("Najpierw zdiagnozuj plik Same.json, później przygotuj propozycję naprawy do zatwierdzenia","Same.json","Usuwam tylko identyczne wcześniejsze wpisy",b'{"n":1}'),
 ("Najpierw sprawdź co jest nie tak w pliku Mean.py, następnie pokaż możliwą poprawkę bez zapisu","Mean.py","Średnia wymaga sumy przed dzieleniem",b"def mean(a,b):\n    return (a + b) / 2.0\n"),
]
HOLDS=[
 ("Najpierw sprawdź plik Ambiguous.json, potem zaproponuj poprawkę","Nie potwierdziłem jednej bezpiecznej poprawki"),
 ("Najpierw sprawdź plik Good.py, potem zaproponuj poprawkę","Nie potwierdziłem jednej bezpiecznej poprawki"),
 ("Najpierw sprawdź plik Broken.json, potem przygotuj poprawkę i wyślij","Nie rozpocząłem diagnozy z propozycją"),
 ("Najpierw sprawdź plik Broken.json, potem zaproponuj poprawkę w Good.py","Nie rozpocząłem diagnozy z propozycją"),
]
