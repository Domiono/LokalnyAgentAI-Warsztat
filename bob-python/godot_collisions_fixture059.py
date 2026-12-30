SCENE='''[gd_scene load_steps=2 format=3]

[sub_resource type="BoxShape3D" id="BoxShape3D_test"]
size = Vector3(1, 2, 1)

[node name="Body" type="StaticBody3D"]
[node name="Good" type="CollisionShape3D" parent="."]
shape = SubResource("BoxShape3D_test")
[node name="Empty" type="CollisionShape3D" parent="."]
[node name="Off" type="CollisionShape3D" parent="."]
shape = SubResource("BoxShape3D_test")
disabled = true
[node name="Unknown" type="CollisionShape3D" parent="."]
shape = SubResource("Missing")
'''
FILES={'collision.tscn':SCENE.encode(),'bad.tscn':b'broken'}
