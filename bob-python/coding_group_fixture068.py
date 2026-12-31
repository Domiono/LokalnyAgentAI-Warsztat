FILES={
"checkout_fee.py":b"def fee(x,y):\r\n    return x + y + 7\r\n",
"checkout_average.py":b"def avg(a,b):\n    return a + b / 2\n",
"checkout.py":b"from checkout_fee import fee\nfrom checkout_average import avg\ndef checkout_total(a,b):\n    return fee(a,b) + avg(a,b)\n",
"test_fee.py":b"from checkout_fee import fee\ndef test_fee():\n    assert fee(2,3) == 13\n    assert fee(4,5) == 27\n    assert fee(0,4) == 7\n    assert fee(8,2) == 23\n",
"test_average.py":b"from checkout_average import avg\ndef test_average():\n    assert avg(8,2) == 5\n    assert avg(5,5) == 5\n    assert avg(0,3) == 1.5\n    assert avg(2,3) == 2.5\n",
"test_checkout.py":b"from checkout import checkout_total\ndef test_checkout():\n    assert checkout_total(2,3) == 15.5\n    assert checkout_total(4,5) == 31.5\n    assert checkout_total(0,4) == 9\n    assert checkout_total(8,2) == 28\n"}
GOAL="Koszyk źle liczy końcową kwotę, popraw to"
READ="Koszyk źle liczy końcową kwotę, tylko sprawdź"
EXPECTED={"checkout_fee.py":FILES["checkout_fee.py"].replace(b"x + y",b"x * y"),"checkout_average.py":FILES["checkout_average.py"].replace(b"a + b",b"(a + b)")}
