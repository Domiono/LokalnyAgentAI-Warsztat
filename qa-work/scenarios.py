"""Each test suite uses a new project with synthetic fixtures only."""
import json
from pathlib import Path


def cases(suite):
    rows = json.loads(Path(__file__).with_name(suite+".json").read_text(encoding="utf-8"))
    assert isinstance(rows, list) and rows
    return rows


def fixtures(folder, suite):
    if suite == "trwalosc":
        from mixed059 import prepare
        prepare(folder)
        return
    if suite == "pytania":
        for name in ("price.py","price.gd"):
            (folder/name).write_bytes(FILE_PAIRS[name][0])
    if suite == "ustawienia":
        import godot_timing059
        (folder/"project.godot").write_bytes(godot_timing059.example())
    if suite == "trace_docs":
        import trace_fixtures
        trace_fixtures.create(folder)
    if suite in ("dopasowanie","zestaw"):
        for name in ("cost.py","span.gd"):
            (folder/name).write_bytes(FILE_PAIRS[name][0])
        (folder/"same.py").write_bytes(b"def same(a,b):\n    return a + b + b\n")
    if suite in ("regresja","korekta"):
        (folder/"math.py").write_bytes(FILE_PAIRS["math.py"][0])
    if suite == "obrazy":
        import obrazy_fixtures
        obrazy_fixtures.create(folder)
    if suite == "diagnoza":
        for name in ("cases.gd","ratio.py"):
            (folder/name).write_bytes(FILE_PAIRS[name][0])
        problem=(b'Traceback (most recent call last):\n  File "C:\\demo\\entry.py", line 7, in main\n'
                 b'    ratio(6,0)\n  File "C:\\demo\\ratio.py", line 2, in ratio\n    return a / b\n'
                 b'           ~~^~~\nZeroDivisionError: division by zero\n')
        (folder/"blad.txt").write_bytes(problem)
        (folder/"inny.txt").write_bytes(problem.replace(b"line 2",b"line 55"))
        (folder/"engine.txt").write_bytes(b"Godot Engine\n\nSCRIPT ERROR: Division by zero error in operator '/'.\n"
                b"         at: pieces (res://cases.gd:3)\n         GDScript backtrace (most recent call first):\n"
                b"             [0] pieces (res://cases.gd:3)\n")
    if suite == "funkcje":
        for name,(before,_) in FILE_PAIRS.items():
            if name in ("math.py","inventory.gd"):
                (folder/name).write_bytes(before)
        (folder/"other.py").write_bytes(b"def other(x):\n    return x / 0\n")
    if suite == "kontekst":
        import kontekst_fixtures
        kontekst_fixtures.create(folder)

    if suite == "grafika":
        import grafika_fixtures
        grafika_fixtures.create(folder)

    if suite == "programowanie":
        (folder/"Game.json").write_bytes(ORIGINAL)
        (folder/"Bad.json").write_bytes(ORIGINAL.replace(b'"fps": 30', b'"fps": 30, "fps": 40'))


ORIGINAL = ('{\r\n<<<<<<< HEAD\r\n  "fps": 30\r\n||||||| base\r\n  "fps": 15\r\n'
            '=======\r\n  "fps": 60\r\n>>>>>>> next\r\n}\r\n').encode()
FIXED = b'{\r\n  "fps": 60\r\n}\r\n'

MEAN=b"def average(x, y):\r\n    return x + y / 2\r\n"
STOCK=b"extends RefCounted\nfunc stock(a: int, b: int) -> int:\n    return a - b\n"
RATIO=b"def ratio(a, b):\r\n    return a / b\r\n"
PIECES=b"extends RefCounted\nfunc pieces(a: int, b: int) -> int:\n    return a / b"
COST=b"def fee(x,y):\r\n    return x + y + 7\r\n"
SPAN=b"extends RefCounted\nfunc span(a: int, b: int) -> int:\n    return a + b * 3"
PRICE=b"def price(x,y):\r\n    return x + x + y\r\n"
PRICE_GD=b"extends RefCounted\nfunc price(x: int,y: int) -> int:\n    return x + x + y"
FILE_PAIRS={
    "price.py":(PRICE,PRICE.replace(b"x + x + y",b"x * x + y")),
    "price.gd":(PRICE_GD,PRICE_GD.replace(b"x + x + y",b"x + x * y")),
    "cost.py":(COST,COST.replace(b"x + y",b"x * y")),
    "span.gd":(SPAN,SPAN.replace(b"a + b",b"(a + b)")),
    "ratio.py":(RATIO,RATIO.replace(b"a / b",b"-1 if b == 0 else a / b")),
    "cases.gd":(PIECES,PIECES.replace(b"a / b",b"17 if b == 0 else a / b")),
    "Game.json":(ORIGINAL,FIXED),
    "math.py":(MEAN,MEAN.replace(b"x + y / 2",b"(x + y) / 2.0")),
    "inventory.gd":(STOCK,STOCK.replace(b"return a - b",b"return maxi(0, a - b)")),
}
