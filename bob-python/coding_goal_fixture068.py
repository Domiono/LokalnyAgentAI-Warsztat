PRICE=b"def total(price, discount):\n    return price + discount\n"
ASSERTS=b"from checkout import total\n\ndef test_total():\n    assert total(100, 20) == 80\n    assert total(50, 5) == 45\n    assert total(7, 2) == 5\n    assert total(10, 0) == 10\n"
GATE=b'def allow(name: str, enabled: bool) -> bool:\n    return enabled or name.startswith("vip")\n'
CASES=b"name;enabled;expected\ntekst:vipA;bool:true;bool:true\ntekst:normal;bool:true;bool:false\ntekst:vipB;bool:false;bool:false\ntekst:anon;bool:false;bool:false\n"
FILES={"checkout.py":PRICE,"test_checkout.py":ASSERTS,"vip_access.py":GATE,"vip_access.cases.csv":CASES}
PRICE_GOAL="Po naliczeniu rabatu kwota koszyka rosnie zamiast malec, ogarnij to"
GATE_GOAL="Nieprawidlowo wpuszcza do VIP access nieaktywnego klienta VIP, popraw"
READ_GOAL="Sprawdz dlaczego kwota koszyka jest bledna po rabacie, bez zmian"
PRICE_EXPECTED=PRICE.replace(b"price + discount",b"price - discount")
GATE_EXPECTED=GATE.replace(b"enabled or",b"enabled and")
