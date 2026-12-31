Q="Gra sie zacina"
FILES={"project.godot":b'config_version=5\n[application]\nconfig/name="Test"\n',
"player.gd":b'extends Node\nfunc _ready():\n\tload("res://ready.tres")\nfunc _process(delta: float) -> void:\n\tvar note = "load(ignored)"\n\t# FileAccess.open("ignored")\n\tvar resource = ResourceLoader.load("res://a.tres")\n\tif delta > 0:\n\t\tvar f = FileAccess.open("res://test.txt", FileAccess.READ)\nfunc _physics_process(delta):\n\tvar image = Image.load_from_file("res://a.png")\nfunc other():\n\tload("res://other.tres")\n',
"clean.gd":b'extends Node\nfunc _process(delta):\n\tpass\n',
"unsupported.gd":b'extends Node\nvar text = """abc"""\n'}
EXPECTED="Bezpośrednie wywołania w funkcjach klatkowych: 3"
def check(answer):
 assert EXPECTED in answer and "player.gd:7 — _process: ResourceLoader.load" in answer and "player.gd:9 — _process: FileAccess.open" in answer and "player.gd:11 — _physics_process: Image.load_from_file" in answer
 assert "player.gd:3" not in answer and "player.gd:5" not in answer and "player.gd:6" not in answer and "player.gd:13" not in answer
 assert "pominięte skrypty: 1" in answer and "nie zmierzona przyczyna spadku FPS" in answer
