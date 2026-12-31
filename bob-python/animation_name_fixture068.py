WALK_SCENE=b'''[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://Player.gd" id="1"]

[sub_resource type="Animation" id="Anim_walk"]
resource_name = "walk"
length = 1.0

[sub_resource type="AnimationLibrary" id="Lib"]
_data = {
&"walk": SubResource("Anim_walk")
}

[node name="Player" type="Node2D"]
script = ExtResource("1")

[node name="AnimationPlayer" type="AnimationPlayer" parent="."]
libraries = {
&"": SubResource("Lib")
}
'''
WALK_SCRIPT=b'extends Node2D\r\nfunc chosen():\r\n\t$AnimationPlayer.play("wlak")\r\n'
FILES={"Player.tscn":WALK_SCENE,"Player.gd":WALK_SCRIPT,"project.godot":b'[application]\nconfig/name="BobAnimationQA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n'}
GOAL="Animacja chodzenia nie działa, popraw to"
READ="Animacja chodzenia nie działa, tylko sprawdź"
EXPECTED=WALK_SCRIPT.replace(b'"wlak"',b'"walk"')
JUMP_SCENE=WALK_SCENE.replace(b"walk",b"jump").replace(b'"AnimationPlayer" type="AnimationPlayer"',b'"Motion" type="AnimationPlayer"')
JUMP_SCRIPT=b'extends Node2D\nfunc chosen():\n\tget_node("Motion").play("jmup")\n'
JUMP_FILES={**FILES,"Player.tscn":JUMP_SCENE,"Player.gd":JUMP_SCRIPT}
JUMP_GOAL="Animacja skoku nie działa, ogarnij to"
JUMP_EXPECTED=JUMP_SCRIPT.replace(b'"jmup"',b'"jump"')
