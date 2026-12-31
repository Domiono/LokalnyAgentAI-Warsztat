FILES={"src/shop/__init__.py":b"",
       "src/shop/panel.py":b"from .former import checkout as total, Receipt\r\nvalue = total(2)\r\n",
       "src/shop/current.py":b"def checkout(x):\n    return x+1\nclass Receipt:\n    pass\n",
       "src/shop/other.py":b"def unrelated(x):\n    return x\n"}
TASK="Aplikacja nie uruchamia sie, blad importu, popraw"
EXPECTED=FILES["src/shop/panel.py"].replace(b".former",b".current")
