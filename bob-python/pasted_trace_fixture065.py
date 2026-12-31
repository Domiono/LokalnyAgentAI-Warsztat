FILES={"main.py":b"from calc import calc\nresult=calc(5)\n","calc.py":b"def calc(x):\n    return x/0\n"}
Q='Co oznacza ten blad?\nTraceback (most recent call last):\n  File "/private_example/main.py", line 2, in <module>\n    result=calc(5)\n  File "/private_example/calc.py", line 2, in calc\n    return x/0\nZeroDivisionError: opaque-customer'
EXPECTED="ramki 2, lokalnie potwierdzone 2/2"
STALE_EXPECTED="ramki 2, lokalnie potwierdzone 1/2"
