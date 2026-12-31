from assetrepair_fixture061 import FILES as BASE,EXPECTED
FILES=dict(BASE)
FILES["project.godot"]=b'config_version=5\n[application]\nrun/main_scene="res://main.tscn"\n'
FILES["main.tscn"]=b'[gd_scene format=3]\n[ext_resource type="Script" path="res://controller.gd" id="1"]\n[node name="Main" type="Node"]\nscript = ExtResource("1")\n'
FILES["spare.tscn"]=b'[gd_scene format=3]\n[node name="Spare" type="Node"]\n'
MOVED=FILES["project.godot"].replace(b"main.tscn",b"spare.tscn")
Q="Gra sie nie uruchamia"
REPAIR="Napraw to"
FIRST="startową: old/icon.png"
PROPOSAL="Ponownie sprawdziłem problem startowy. Przygotowałem zmianę w controller.gd"
