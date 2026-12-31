FILES={"Cost.py":b"def fee(x,y):\r\n    return x + y + 7\r\n","Average.py":b"def avg(a,b):\n  return a + b / 2\n"}
SAVE1="Zapamietaj testy w Cost.py dla 2 i 3 wynik 13 oraz 4 i 5 wynik 27 oraz 0 i 4 wynik 7"
SAVE2="Zapamietaj testy w Average.py dla 8 i 2 wynik 5 oraz 5 i 5 wynik 5 oraz 0 i 3 wynik 1.5"
Q="Napraw bledy z zapisanych testow projektu"
EXPECTED="Znalazłem jedną poprawkę dla każdego z 2 plików"
REPAIRED={"Cost.py":FILES["Cost.py"].replace(b"x + y",b"x * y"),"Average.py":FILES["Average.py"].replace(b"a + b",b"(a + b)")}
