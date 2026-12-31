FILES={"rates.py":b"def cost(price, discount):\n    return price - discount\n",
       "invoice.py":b"from rates import cost\ndef invoice_total(price, discount):\n    return cost(price, discount) + 2\n",
       "test_invoice.py":b"from invoice import invoice_total\n\ndef test_invoice():\n    assert invoice_total(100, 20) == 82\n    assert invoice_total(50, 5) == 47\n    assert invoice_total(7, 2) == 7\n    assert invoice_total(10, 0) == 12\n",
       "test_rates.py":b"from rates import cost\n\ndef test_rates():\n    assert cost(100, 20) == 120\n    assert cost(50, 5) == 55\n    assert cost(7, 2) == 9\n    assert cost(10, 0) == 10\n"}
GOAL="Cena nie liczy dopłaty, popraw to"
REVIEW="Czy ta zmiana może coś zepsuć?"
CANDIDATE=FILES["rates.py"].replace(b" - ",b" + ")
SAFE={**FILES,"test_invoice.py":FILES["test_invoice.py"].replace(b"== 82",b"== 122").replace(b"== 47",b"== 57").replace(b"== 7\n",b"== 11\n")}
