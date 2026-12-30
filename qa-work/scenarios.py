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
    if suite == "funkcje":
        for name,(before,_) in FILE_PAIRS.items():
            if name!="Game.json":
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
FILE_PAIRS={
    "Game.json":(ORIGINAL,FIXED),
    "math.py":(MEAN,MEAN.replace(b"x + y / 2",b"(x + y) / 2.0")),
    "inventory.gd":(STOCK,STOCK.replace(b"return a - b",b"return maxi(0, a - b)")),
}
