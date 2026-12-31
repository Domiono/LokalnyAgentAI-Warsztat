TASK="Nie znajduje wezla, napraw"
SCENE=b'[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://Menu.gd" id="1"]\n\n[node name="Menu" type="Control"]\nscript = ExtResource("1")\n\n[node name="PlayButton" type="Button" parent="."]\n'
SCRIPT=b'extends Control\nfunc chosen():\n\treturn get_node("PlayButon")\n'
EXPECTED=SCRIPT.replace(b"PlayButon",b"PlayButton")
FILES={"Menu.tscn":SCENE,"Menu.gd":SCRIPT,"project.godot":b'[application]\nconfig/name="BobNodeQA"\n'}
