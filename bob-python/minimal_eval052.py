"""Comparison of a smaller response protocol against previous diagnosis.
Synthetic examples only. No generated code is executed."""
import sys
import small_coder_benchmark048 as bench
from minimal_edit052 import minimal_proposal
mode,group,profile=sys.argv[1:]
if group=="heldout":import heldout049
elif group=="godot":import godot_fresh049
elif group=="fresh":
 bench.CASES=[
 ("hours","duration.py","def minutes(hours, extra):\n    return hours * 100 + extra\n","Czas trwa 2 godziny i 15 minut, ale wynik to 215. Powinien być w minutach, czyli 135. Napraw, nic nie zapisuj.",["def minutes(hours, extra):\n    return hours * 60 + extra\n"]),
 ("limit","cart_quantity.py","def remove(qty, amount):\n    return qty - amount\n","Po zmniejszeniu ilości w koszyku wynik może być ujemny. Ilość nie może spaść poniżej zera. Popraw bez zapisu.",["def remove(qty, amount):\n    return max(0, qty - amount)\n","def remove(qty, amount):\n    return max(qty - amount, 0)\n"]),
 ("tax","bill.py","def gross(net, rate):\n    return net * rate\n","Cena brutto zawiera tylko podatek, brakuje kwoty netto. Dla 100 i stawki 0.23 ma być 123. Popraw kod bez zapisu.",["def gross(net, rate):\n    return net * (1 + rate)\n","def gross(net, rate):\n    return net + net * rate\n"]),
 ("reverse","display.py","def newest(rows):\n    return sorted(rows, reverse=False)\n","Lista dat pokazuje najstarsze na początku. Chcę najnowsze na początku, bez zmieniania innych funkcji. Popraw, nie zapisuj.",["def newest(rows):\n    return sorted(rows, reverse=True)\n"]),
 ("alpha","opacity.gd","extends RefCounted\nfunc visible_alpha(v: float) -> float:\n    return v\n","Przezroczystość powinna mieć zawsze zakres od 0 do 1. Popraw skrypt GDScript bez zapisu.",["extends RefCounted\nfunc visible_alpha(v: float) -> float:\n    return clampf(v, 0.0, 1.0)\n","extends RefCounted\nfunc visible_alpha(v: float) -> float:\n    return clamp(v, 0.0, 1.0)\n"]),
 ("speed","coordinates.gd","extends RefCounted\nfunc speed(distance: float, elapsed: float) -> float:\n    return distance * elapsed\n","Prędkość ma być odległością podzieloną przez czas, a nie iloczynem. Zakładaj czas dodatni. Popraw bez zapisu.",["extends RefCounted\nfunc speed(distance: float, elapsed: float) -> float:\n    return distance / elapsed\n"])
 ]
 original=bench.accepted
 def accept(path,task,source,proposed,expected):
  if path.endswith(".gd"):return any("".join(proposed.split())=="".join(x.split()) for x in expected)
  return original(path,task,source,proposed,expected)
 bench.accepted=accept
elif group!="base":raise ValueError(group)
if mode=="minimal":bench.diagnose=minimal_proposal
elif mode!="baseline":raise ValueError(mode)
sys.argv=[sys.argv[0],profile]
bench.main()
