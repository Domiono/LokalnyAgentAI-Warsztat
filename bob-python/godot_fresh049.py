"""New independent GDScript cases after guard; no returned code execution."""
import small_coder_benchmark048 as bench
bench.CASES=[
("smooth","camera_blend.gd","extends RefCounted\n\nfunc step_blend(current: float, target: float, weight: float) -> float:\n    return current + target * weight\n","Przejście kamery z bieżącej wartości do docelowej jest za duże. Przy wadze 0 ma dać wartość bieżącą, przy 1 docelową. Popraw liniową interpolację, pokaż kod bez zapisu.",[
"extends RefCounted\n\nfunc step_blend(current: float, target: float, weight: float) -> float:\n    return lerpf(current, target, weight)\n","extends RefCounted\n\nfunc step_blend(current: float, target: float, weight: float) -> float:\n    return lerp(current, target, weight)\n","extends RefCounted\n\nfunc step_blend(current: float, target: float, weight: float) -> float:\n    return current + (target - current) * weight\n"]),
("avoid_zero","scale.gd","extends RefCounted\n\nfunc ratio(distance: float, scale: float) -> float:\n    return distance / scale\n","Jeśli skala wynosi dokładnie zero, zwróć 0.0 zamiast dzielić przez zero. Dla każdej innej skali zachowaj dotychczasowe obliczenie. Popraw kod bez zapisu.",[
"extends RefCounted\n\nfunc ratio(distance: float, scale: float) -> float:\n    if scale == 0.0:\n        return 0.0\n    return distance / scale\n","extends RefCounted\n\nfunc ratio(distance: float, scale: float) -> float:\n    return 0.0 if scale == 0.0 else distance / scale\n","extends RefCounted\n\nfunc ratio(distance: float, scale: float) -> float:\n    return distance / scale if scale != 0.0 else 0.0\n"]),
("distance","distance.gd","extends RefCounted\n\nfunc horizontal_distance(a: Vector2, b: Vector2) -> float:\n    return (a - b).length_squared()\n","Odległość między punktami 2D jest w kwadracie. Potrzebuję normalnej odległości w jednostkach świata, a nie jej kwadratu. Popraw GDScript, pokaż kod bez zapisu.",[
"extends RefCounted\n\nfunc horizontal_distance(a: Vector2, b: Vector2) -> float:\n    return (a - b).length()\n","extends RefCounted\n\nfunc horizontal_distance(a: Vector2, b: Vector2) -> float:\n    return a.distance_to(b)\n","extends RefCounted\n\nfunc horizontal_distance(a: Vector2, b: Vector2) -> float:\n    return b.distance_to(a)\n"])
]
def normalized(source):
 return ''.join(line.rstrip().removesuffix(';').strip() for line in source.splitlines()).replace(' ','').replace('\t','')
def accepted(path,task,source,proposed,expected):
 from gdscript_guard049 import issue
 return issue(proposed) is None and any(normalized(proposed)==normalized(x) for x in expected)
bench.accepted=accepted
if __name__=="__main__":bench.main()
