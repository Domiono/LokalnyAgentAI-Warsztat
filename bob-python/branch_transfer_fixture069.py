OLD=b"def discount(x,y):\r\n    if x > y:\r\n        return x + 10\r\n    else:\r\n        return x - 1\r\n"
FIXED=OLD.replace(b"x > y",b"x >= y")
DEST=b"def reward(a,b):\r\n    if a > b:\r\n        return a + 10\r\n    else:\r\n        return a - 1\r\n"
DEST_FIXED=DEST.replace(b"a > b",b"a >= b")
SAVE="Zapisz testy w cost.py dla 5 i 5 wynik 15 oraz 10 i 2 wynik 20 oraz 2 i 6 wynik 1"
REPAIR="Napraw wzor w cost.py wedlug zapisanych testow"
LEARN="Zapamietaj sprawdzona naprawe wzoru"
SAME_TEST=SAVE.replace("cost.py","total.py")
DEST_TEST="Zapisz testy w total.py dla 7 i 7 wynik 17 oraz 8 i 1 wynik 18 oraz 3 i 9 wynik 2"
TRANSFER="Przenies sprawdzona naprawe wzoru z cost.py do total.py"
