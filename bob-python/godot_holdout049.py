"""Fresh GDScript fixtures, compare only authored safe reference text. Do not execute model output."""
import small_coder_benchmark048 as bench
bench.CASES=[
("fill_limit","tank.gd","extends RefCounted\n\nfunc fill_level(level: float, amount: float) -> float:\n    return level + amount\n","Wskaźnik poziomu wody może przekraczać 100 lub spada poniżej 0. Po zmianie musi być ograniczony do 0..100. Popraw kod i pokaż zmianę bez zapisania.",[
"extends RefCounted\n\nfunc fill_level(level: float, amount: float) -> float:\n    return clampf(level + amount, 0.0, 100.0)\n",
"extends RefCounted\n\nfunc fill_level(level: float, amount: float) -> float:\n    return clamp(level + amount, 0, 100)\n",
"extends RefCounted\n\nfunc fill_level(level: float, amount: float) -> float:\n    return clampf(level + amount, 0, 100)\n",
"extends RefCounted\n\nfunc fill_level(level: float, amount: float) -> float:\n    return clamp(level + amount, 0.0, 100.0)\n"]),
("walk_distance","walk.gd","extends RefCounted\n\nfunc step_distance(speed: float, delta: float) -> float:\n    return speed\n","Postać w grze porusza się szybciej przy wyższym FPS. Dystans pojedynczej klatki ma wynikać z prędkości i czasu delta. Znajdź błąd i pokaż poprawkę, nic nie zapisuj.",[
"extends RefCounted\n\nfunc step_distance(speed: float, delta: float) -> float:\n    return speed * delta\n",
"extends RefCounted\n\nfunc step_distance(speed: float, delta: float) -> float:\n    return delta * speed\n"]),
("angle_wrap","view.gd","extends RefCounted\n\nfunc turn_angle(angle: float, change: float) -> float:\n    return angle + change\n","Kąt obrotu kamery w stopniach czasami wychodzi poza zakres 0 do 360. Po dodaniu zmiany ma zawijać również ujemne wartości. Popraw kod GDScript, pokaż zmianę ale nie zapisuj.",[
"extends RefCounted\n\nfunc turn_angle(angle: float, change: float) -> float:\n    return fposmod(angle + change, 360.0)\n",
"extends RefCounted\n\nfunc turn_angle(angle: float, change: float) -> float:\n    return fposmod(angle + change, 360)\n",
"extends RefCounted\n\nfunc turn_angle(angle: float, change: float) -> float:\n    return wrapf(angle + change, 0.0, 360.0)\n",
"extends RefCounted\n\nfunc turn_angle(angle: float, change: float) -> float:\n    return wrapf(angle + change, 0, 360)\n"])
]
def accepted(path,task,source,proposed,expected):
    return any(''.join(proposed.split())==''.join(x.split()) for x in expected)
bench.accepted=accepted
if __name__=='__main__':bench.main()
