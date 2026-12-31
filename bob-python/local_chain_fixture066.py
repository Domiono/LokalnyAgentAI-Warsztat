PY=b"def checkout_price(price,qty):\r\n    subtotal = price + qty\r\n    shipping = subtotal * 0.1\r\n    return subtotal + shipping\r\n"
GD=b"extends RefCounted\nfunc render_scale(width: int, height: int) -> int:\n\tvar base: int = width + height\n\tvar margin := base + 4\n\treturn margin\n"
FILES={"Invoice.py":PY,"Scale.gd":GD}
SAVE_PY="Zapisz testy w Invoice.py dla 10 i 2 wynik 22 oraz 20 i 3 wynik 66 oraz 5 i 4 wynik 22 oraz 8 i 7 wynik 61.6"
SAVE_GD="Zapisz testy w Scale.gd dla 2 i 3 wynik 10 oraz 4 i 5 wynik 24 oraz 0 i 4 wynik 4"
TASK_PY="Koszyk zaniża mi cenę, ogarnij to"
TASK_GD="Gra zle wyswietla obraz, popraw to"
EXPECTED_PY=PY.replace(b"price + qty",b"price * qty")
EXPECTED_GD=GD.replace(b"width + height",b"width * height")
