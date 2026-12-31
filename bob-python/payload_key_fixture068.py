CART={"cart_api.py":b'def payload(amount):\n    return {"total": amount, "unit": "PLN"}\n',
      "checkout.py":b'from cart_api import payload\r\ndef checkout_total(value):\r\n    return payload(value)["totla"]\r\n',
      "test_checkout.py":b'from checkout import checkout_total\ndef test_checkout():\n    assert checkout_total(12) == 12\n    assert checkout_total(35) == 35\n    assert checkout_total(0) == 0\n    assert checkout_total(91) == 91\n'}
SAVE={"save_api.py":b"def save_payload(folder):\n    return {'destination': folder, 'kind': 'folder'}\n",
      "save_reader.py":b"from save_api import save_payload as payload\ndef save_destination(name):\n    return payload(name)['destinaton']\n",
      "test_save_reader.py":b"from save_reader import save_destination\ndef test_save():\n    assert save_destination('alpha') == 'alpha'\n    assert save_destination('backup') == 'backup'\n    assert save_destination('moon') == 'moon'\n"}
CASES=[(CART,"Koszyk nie działa, popraw to","checkout.py",b'"totla"',b'"total"'),(SAVE,"Zapis nie działa, ogarnij to","save_reader.py",b"'destinaton'",b"'destination'")]
