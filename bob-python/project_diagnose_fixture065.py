TASK="Sprawdz caly projekt, przycisk nie reaguje"
SAVE="Zapamietaj testy funkcji Price.py dla 100 i 20 wynik 80 oraz 100 i 1 wynik 0"
FILES={"core/logic.py":b"def handle_click(state):\n    return (state + 1\n",
       "panel.py":b"from core.logic import handle_click as click\nresult = click(1)\n",
       "pkg/__init__.py":b"",
       "pkg/app.py":b"from .gone import fn\n",
       "G.gd":b"extends RefCounted\nfunc frame(v: float) -> float:\n    return v % 2.0\n",
       "Price.py":b"def discount(a,b):\n    return a*(1-b)\n"}
