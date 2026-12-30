"""Public synthetic QA assets, no user files."""
from material_jobs import png_bytes
SCRIPT=b'extends Node\r\nconst ICON = preload("res://old/icon.png") # exact literal\r\n# preload("res://old/icon.png") must stay unchanged\r\nfunc _ready():\r\n    print("ready")\r\n'
EXPECTED=SCRIPT.replace(b'preload("res://old/icon.png") # exact literal',b'preload("res://textures/icon.png") # exact literal')
FILES={"project.godot":b'config_version=5\n[application]\nconfig/name="Synthetic QA"\n',"controller.gd":SCRIPT,"textures/icon.png":png_bytes(1,1,bytes([200,100,50]),3),"other.gd":b'extends Node\n# same icon path is not a change target\n'}
