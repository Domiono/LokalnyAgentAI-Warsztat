"""Fresh synthetic coding scenarios. Never execute model-generated code."""
import small_coder_benchmark048 as bench
bench.CASES=[
("inventory","stock.py","def take(stock, amount):\n    if amount > stock:\n        return stock\n    return stock + amount\n","W magazynie po wydaniu towaru stan rośnie zamiast maleć. Gdy brakuje towaru, stan powinien pozostać bez zmian. Znajdź przyczynę i pokaż poprawkę, nie zapisuj.",[
"def take(stock, amount):\n    if amount > stock:\n        return stock\n    return stock - amount\n"]),
("blank","labels.py","def clean(label):\n    if label is None:\n        return ''\n    return label.strip().upper()\n","Etykiety po oczyszczeniu zmieniają wielkość liter. Mają zachować oryginalną wielkość liter, usunąć tylko białe znaki na końcach, a None ma nadal dawać pusty tekst. Popraw kod, nic nie zapisuj.",[
"def clean(label):\n    if label is None:\n        return ''\n    return label.strip()\n"]),
("booking","reservation.py","def overlaps(start, end, other_start, other_end):\n    return start <= other_end and other_start <= end\n","Dwie rezerwacje stykające się końcem pierwszej i początkiem drugiej nie powinny ze sobą kolidować. Ujemnie nie wpływaj na rzeczywiste nakładanie się. Znajdź błąd w kodzie i zaproponuj poprawkę, bez zapisu.",[
"def overlaps(start, end, other_start, other_end):\n    return start < other_end and other_start < end\n",
"def overlaps(start, end, other_start, other_end):\n    return other_start < end and start < other_end\n",
"def overlaps(start, end, other_start, other_end):\n    return not (end <= other_start or other_end <= start)\n"]),
("game_timer","weather_clock.gd","extends RefCounted\n\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\n    return hour + delta * rate\n","Zegar pogody w grze po północy pokazuje 24, 25 itd. Powinien wracać do zakresu 0 do 24 bez zmiany tempa czasu. Pokaż poprawkę skryptu, nic nie zapisuj.",[
"extends RefCounted\n\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\n    return fposmod(hour + delta * rate, 24.0)\n",
"extends RefCounted\n\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\n    return fposmod(hour + delta * rate, 24)\n"]),
("pagination","catalog.py","def page(items, number, size):\n    start = number * size\n    return items[start:start + size]\n","Pierwsza strona katalogu pomija pierwsze produkty. Numerowanie stron ma zaczynać się od 1, nie od 0, rozmiar strony zachowaj. Popraw kod i pokaż zmianę, nic nie zapisuj.",[
"def page(items, number, size):\n    start = (number - 1) * size\n    return items[start:start + size]\n",
"def page(items, number, size):\n    start = number * size - size\n    return items[start:start + size]\n"]),
("division","stats.py","def mean(values):\n    return sum(values) / len(values)\n","Gdy lista wartości jest pusta, statystyki się wyłączają z błędem dzielenia. Dla pustej listy chcę 0, a dla innych zwykłą średnią. Znajdź przyczynę i pokaż poprawkę bez zapisywania.",[
"def mean(values):\n    if not values:\n        return 0\n    return sum(values) / len(values)\n",
"def mean(values):\n    return sum(values) / len(values) if values else 0\n",
"def mean(values):\n    if len(values) == 0:\n        return 0\n    return sum(values) / len(values)\n"])
]
original=bench.accepted
def accepted(path,task,source,proposed,expected):
    if path.endswith('.gd'):
        # Whitespace only normalization, no execution of any returned code.
        return any(''.join(proposed.split())==''.join(x.split()) for x in expected)
    return original(path,task,source,proposed,expected)
bench.accepted=accepted
if __name__=='__main__':bench.main()
