FILES={"Invoice.py":b"from billing.price import charge as fee\r\ndef checkout_price(price,qty):\r\n    return fee(price,qty) + 7\r\n",
       "billing/__init__.py":b"",
       "billing/price.py":b"def charge(price,qty):\r\n    return price + qty\r\n",
       "billing/unrelated.py":b"def other(price,qty):\n    return price + qty + 1\n",
       "Audit.py":b"from billing.price import charge\ndef total(price,qty):\n    return charge(price,qty) + 1\n"}
SAVE="Zapisz testy wywolan w Invoice.py dla 10 i 2 wynik 27 oraz 20 i 3 wynik 67 oraz 0 i 5 wynik 7 oraz 7 i 4 wynik 35"
SAVE_HELPER="Zapisz testy w billing/price.py dla 10 i 2 wynik 20 oraz 20 i 3 wynik 60 oraz 0 i 5 wynik 0"
SAVE_OTHER="Zapisz testy wywolan w Audit.py dla 10 i 2 wynik 13 oraz 20 i 3 wynik 24 oraz 0 i 5 wynik 6"
TASK="Koszyk zaniza mi cene, ogarnij to"
EXPECTED=FILES["billing/price.py"].replace(b"price + qty",b"price * qty")
