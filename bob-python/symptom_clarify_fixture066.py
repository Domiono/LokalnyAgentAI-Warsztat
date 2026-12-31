SRC=b"def checkout_price(x,y):\r\n    return x + x + y\r\n"
FILES={"Price.py":SRC,"Caller.py":b"from Price import checkout_price as total\nresult=total(1,2)\n"}
SEED="Zapisz testy w Price.py dla 1 i 0 wynik 1 oraz 1 i 1 wynik 2 oraz 3 i 3 wynik 12"
TASK="Koszyk zaniża mi cenę, ogarnij to"
REPLY="powinno być 7"
EXPECTED=SRC.replace(b"x + x",b"x * x")
