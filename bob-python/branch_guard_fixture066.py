PY=b"def discount(price):\r\n    if price > 100:\r\n        return price * 0.9\r\n    else:\r\n        return price\r\n"
GD=b"extends RefCounted\nfunc stock(count: int) -> int:\n\tif count < 10:\n\t\treturn 0\n\treturn count\n"
FILES={"Price.py":PY,"Inventory.gd":GD}
SAVE_PY="Zapisz testy w Price.py dla 50 wynik 50 oraz 100 wynik 90 oraz 200 wynik 180"
SAVE_GD="Zapisz testy w Inventory.gd dla 5 wynik 0 oraz 10 wynik 0 oraz 20 wynik 20"
TASK_PY="Rabat od 100 nie dziala, popraw to"
TASK_GD="Ilosc towaru zle sie liczy, ogarnij to"
EXPECTED_PY=PY.replace(b"price > 100",b"price >= 100")
EXPECTED_GD=GD.replace(b"count < 10",b"count <= 10")
