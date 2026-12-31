TASK="Przycisk nie reaguje, popraw"
SCENE=b'[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://Menu.gd" id="1"]\n\n[node name="Menu" type="Control"]\nscript = ExtResource("1")\n\n[node name="Play" type="Button" parent="."]\n\n[connection signal="pressed" from="Play" to="." method="_on_play_presed"]\n'
SCRIPT=b'extends Control\nvar calls = 0\nfunc _on_play_pressed():\n\tcalls += 1\n'
EXPECTED=SCENE.replace(b'_on_play_presed"',b'_on_play_pressed"')
FILES={"Menu.tscn":SCENE,"Menu.gd":SCRIPT,"project.godot":b'[application]\nconfig/name="BobSignalQA"\n'}
