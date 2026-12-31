FILES={"Price.py":b"def discount(a,b):\n    return a*(1-b)\n","Main.py":b"from Price import discount as price\nresult = price(100,20)\n","Other.py":b"import Price as rates\nresult = rates.discount(100, b=20)\n"}
Q="Sprawdz wplyw poprawki na inne pliki"
PREP="Popraw rabat w pliku Price.py zeby 20 oznaczalo 20 procent"
EXPECTED="zmienione jawne sygnatury 0; sprawdzone wywołania 0; kandydaci na regresje 0"
CHANGED="def discount(a,b,c):\n    return a*(1-b)+c\n"
REGRESSION="zmienione jawne sygnatury 1; sprawdzone wywołania 2; kandydaci na regresje 2"
