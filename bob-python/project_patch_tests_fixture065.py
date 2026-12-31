FILES={"Price.py":b"def discount(a,b):\n    return a*(1-b)\n","Other.py":b"def average(a,b):\n    return (a+b)/2\n"}
SAVE1="Zapamietaj testy funkcji Price.py dla 100 i 20 wynik 80 oraz 100 i 1 wynik 0"
SAVE2="Zapamietaj testy funkcji Other.py dla 6 i 4 wynik 5 oraz 4 i 2 wynik 3"
Q="Przetestuj cala poprawke przed zapisem"
PREP="Popraw rabat w pliku Price.py zeby 20 oznaczalo 20 procent"
EXPECTED="pliki zmieniane 1; przed 3/4, po 3/4; naprawione 1; regresje 1"
GROUP={"Price.py":"def discount(a,b):\n    return a*(1-b/100)\n","Other.py":"def average(a,b):\n    return a+b\n"}
GROUP_EXPECTED="pliki zmieniane 2; przed 3/4, po 1/4; naprawione 1; regresje 3"
