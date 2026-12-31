from repair_lesson_fixture065 import *
DEST=b"def total_fee(a,b):\n    return a + b + 7\n"
DEST_FIXED=DEST.replace(b"a + b",b"a * b")
DEST_TEST="Zapamietaj testy w total.py dla 3 i 7 wynik 28 oraz 5 i 2 wynik 17 oraz 1 i 3 wynik 10"
SAME_TEST=SAVE.replace("cost.py","total.py")
TRANSFER="Przenies sprawdzona naprawe wzoru z cost.py do total.py"
