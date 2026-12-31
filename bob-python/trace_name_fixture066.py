FILES={"main.py":b"from invoice import total\nprint(total(100, 8))\n","invoice.py":b"def total(price, tax):\n    subtotal = price + 10\n    tax_amount = subtotal * tax / 100\n    return subtotal + tax_amunt\n"}
TASK='Napraw ten błąd\nTraceback (most recent call last):\n  File "/private_example/main.py", line 2, in <module>\n    print(total(100, 8))\n  File "/private_example/invoice.py", line 4, in total\n    return subtotal + tax_amunt\nNameError: name \'tax_amunt\' is not defined. Did you mean: \'tax_amount\'?'
EXPECTED=FILES["invoice.py"].replace(b"tax_amunt",b"tax_amount")
