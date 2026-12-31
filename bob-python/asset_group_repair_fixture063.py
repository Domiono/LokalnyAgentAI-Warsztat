from material_jobs import png_bytes
A=b'extends Node\r\nconst ICON = preload("res://old/icon.png") # exact literal\r\n# preload("res://old/icon.png") must stay unchanged\r\n'
B=b'extends Node\nconst ICON = preload("res://old/icon.png")\nfunc get_icon():\n    return load("res://old/icon.png")\n'
FILES={"project.godot":b'config_version=5\n[application]\nconfig/name="Synthetic QA"\n',"A.gd":A,"B.gd":B,"textures/icon.png":png_bytes(1,1,bytes([200,100,50]),3),"Other.gd":b'extends Node\n# res://old/icon.png is not a change target\n'}
EXPECTED={"A.gd":A.replace(b'preload("res://old/icon.png") # exact literal',b'preload("res://textures/icon.png") # exact literal'),"B.gd":B.replace(b'res://old/icon.png',b'res://textures/icon.png')}
Q="Napraw odwolania do zasobu old/icon.png we wszystkich skryptach"
RESULT="Przygotowałem grupę: 2 skrypty, 3 odwołania"
