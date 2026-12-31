SCENE=b'[gd_scene load_steps=2 format=3]\r\n\r\n[ext_resource type="Script" path="res://Menu.gd" id="1"]\r\n\r\n[node name="Menu" type="Control"]\r\nscript = ExtResource("1")\r\n\r\n[node name="Play" type="Button" parent="."]\r\ntext = "Play"\r\n\r\n[node name="Status" type="Label" parent="."]\r\ntext = "Ready"\r\n'
SCRIPT=b'extends Control\nfunc _on_play_pressed():\n\t$Status.text = "PLAY"\n'
FILES={"Menu.tscn":SCENE,"Menu.gd":SCRIPT,"project.godot":b'[application]\nconfig/name="BobMissingSignalQA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n'}
GOAL="Przycisk nie reaguje, popraw to"
READ="Przycisk nie reaguje, tylko sprawdź"
EXPECTED=SCENE+b'\r\n[connection signal="pressed" from="Play" to="." method="_on_play_pressed"]\r\n'
SECOND_SCENE=SCENE.replace(b'"Play"',b'"ContinueGame"').replace(b'"Status"',b'"Message"').replace(b'"Ready"',b'"Waiting"').replace(b"\r\n",b"\n")
SECOND_SCRIPT=b'extends Control\nfunc _on_continue_game_pressed():\n\tget_node("Message").text = "Continue"\n'
SECOND_FILES={**FILES,"Menu.tscn":SECOND_SCENE,"Menu.gd":SECOND_SCRIPT}
SECOND_GOAL="Kliknięcie nie działa, ogarnij to"
SECOND_EXPECTED=SECOND_SCENE+b'\n[connection signal="pressed" from="ContinueGame" to="." method="_on_continue_game_pressed"]\n'
