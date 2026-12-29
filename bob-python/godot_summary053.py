"""Model-free chat access to existing static Godot project adapter."""
from natural_chat import fold
from program_adapters import godot_project
def request(text):
    return fold(text).rstrip(" .!?") in ("sprawdz projekt godot","sprawdz ustawienia projektu godot","pokaz podsumowanie projektu godot","pokaz ustawienia godota")
def report(data):
    settings=data.get("settings",{});main=data.get("main_scene",{});counts=data.get("asset_counts",{})
    renderer=settings.get("rendering/renderer/rendering_method","")
    renderer=renderer if renderer in ("gl_compatibility","mobile","forward_plus") else "niepotwierdzony"
    statuses={"exists":"istnieje","missing":"brakuje pliku","uid_requires_engine":"UID wymaga silnika","not_declared":"nie wskazano","excluded_or_invalid":"niepotwierdzona ścieżka"}
    status=statuses.get(main.get("status"),"niepotwierdzony")
    auto=data.get("autoload",[])
    missing=sum(x.get("reference",{}).get("status")=="missing" for x in auto)
    return f"Projekt Godot: renderer {renderer}; scena startowa: {status}.\nRozpoznane skrypty GDScript: {counts.get('.gd',0)}; sceny TSCN: {counts.get('.tscn',0)}; modele GLB/GLTF: {counts.get('.glb',0)+counts.get('.gltf',0)}.\nAutoload: {len(auto)} odczytanych; brakujące jawne pliki: {missing}."+("\nSpis ograniczony." if data.get("scan_limited") else "")+"\nTo statyczny odczyt konfiguracji i plików, nie test działania gry. Nie uruchomiłem Godota i niczego nie zmieniłem."
def run(w):return report(godot_project(w.root))
