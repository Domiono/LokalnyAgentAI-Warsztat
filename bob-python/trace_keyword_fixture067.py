FILES={"main.py":b"from invoice import total as calc\nresult = calc(100, tax_amunt=8)\nprint(result)\n","invoice.py":b"def total(price, tax_amount):\n    return price + tax_amount\n"}
TASK='Napraw ten błąd\nTraceback (most recent call last):\n  File "/private_example/main.py", line 2, in <module>\n    result = calc(100, tax_amunt=8)\nTypeError: total() got an unexpected keyword argument \'tax_amunt\''
EXPECTED=FILES["main.py"].replace(b"tax_amunt",b"tax_amount")
