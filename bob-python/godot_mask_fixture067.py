SCENE=b'''[gd_scene load_steps=3 format=3]

[sub_resource type="RectangleShape2D" id="RectangleShape2D_player"]
size = Vector2(16, 16)

[sub_resource type="RectangleShape2D" id="RectangleShape2D_floor"]
size = Vector2(200, 16)

[node name="Arena" type="Node2D"]

[node name="Gracz" type="CharacterBody2D" parent="."]
position = Vector2(0, -40)
collision_layer = 1
collision_mask = 1

[node name="Shape" type="CollisionShape2D" parent="Gracz"]
shape = SubResource("RectangleShape2D_player")

[node name="Podloga" type="StaticBody2D" parent="."]
collision_layer = 2
collision_mask = 0

[node name="Shape" type="CollisionShape2D" parent="Podloga"]
shape = SubResource("RectangleShape2D_floor")
'''
TASK="Gracz przenika przez Podloga w scenie arena.tscn - napraw"
FILES={"arena.tscn":SCENE}
EXPECTED=SCENE.replace(b"collision_mask = 1\n",b"collision_mask = 3\n")
