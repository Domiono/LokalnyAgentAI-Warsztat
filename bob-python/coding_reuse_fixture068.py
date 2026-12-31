BOOK={"booking.py":b"def reservation_cost(days, rate):\n    return days + rate\n",
      "booking_rules.py":b"def booking_cost(days, rate):\n    return days * rate\n",
      "receipt.py":b"from booking import reservation_cost\ndef receipt_total(days, rate):\n    return reservation_cost(days, rate)\n",
      "test_booking.py":b"from booking import reservation_cost\n\ndef test_booking():\n    assert reservation_cost(2, 20) == 40\n    assert reservation_cost(5, 10) == 50\n    assert reservation_cost(3, 7) == 21\n    assert reservation_cost(2, 2) == 4\n"}
STOCK={"inventory.py":b"def inventory_count(total, reserved):\n    return total + reserved\n",
       "stock_rules.py":b"def stock_remaining(total, reserved):\n    return total - reserved\n",
       "test_inventory.py":b"from inventory import inventory_count\n\ndef test_inventory():\n    assert inventory_count(10, 2) == 8\n    assert inventory_count(25, 10) == 15\n    assert inventory_count(5, 3) == 2\n    assert inventory_count(8, 0) == 8\n"}
CASES=[(BOOK,"Cena rezerwacji jest nieprawidłowa, popraw to","booking.py","booking_rules.py","booking_cost","days, rate"),(STOCK,"Dostępna ilość nie liczy się po rezerwacji, popraw to","inventory.py","stock_rules.py","stock_remaining","total, reserved")]
def expected(files,path,helper,name,args):
 return ("from "+helper[:-3]+" import "+name+" as bob_local_rule\n").encode()+files[path].split(b"    return ")[0]+("    return bob_local_rule("+args+")\n").encode()
