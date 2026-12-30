SCRIPT='''extends Node
func on_go():
    pass
# func absent():
var literal = "func absent():"
'''
SCENE='''[gd_scene load_steps=2 format=3]
[ext_resource type="Script" path="res://receiver.gd" id="1"]
[node name="Main" type="Node"]
script = ExtResource("1")
[node name="Button" type="Button" parent="."]
[connection signal="pressed" from="Button" to="." method="on_go"]
[connection signal="pressed" from="Button" to="." method="on_go"]
[connection signal="pressed" from="Button" to="." method="absent"]
[connection signal="pressed" from="Missing" to="." method="on_go"]
[connection signal="pressed" from="Button" to="." method="on_go" binds=[1]]
'''
PARTIAL=SCENE.replace('[node name="Button" type="Button" parent="."]','[node name="Button" parent="." instance=ExtResource("2")]')
FILES={"receiver.gd":SCRIPT,"connections.tscn":SCENE,"partial_connections.tscn":PARTIAL}
