FILES={
 "project.godot":"config_version=5\n",
 "first.gd":'extends Node\nconst B = preload("res://sub/second.gd")\n# const Bogus = preload("res://fake.gd")\n',
 "sub/second.gd":'extends "res://first.gd"\n',
 "self.gd":'extends Node\nconst SelfRef := preload("res://self.gd")\n',
 "outside.gd":'extends Node\nconst C = preload("res://missing.gd")\n',
 "held.gd":'extends Node\nvar msg = """literal\nconst B = preload("res://first.gd")\n"""\n',
 "ok.gd":'extends Node\nconst Texture = preload("res://texture.png")\n',
}
