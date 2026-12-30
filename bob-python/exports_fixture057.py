FILES={
'config.gd':b'extends Node\n@export var speed: float = 2.0\n@export var title: String = "test"\n@export var health := 10\n@export_range(0, 100) var volume = 20\n',
'main.tscn':b'[gd_scene format=3]\n[ext_resource type="Script" path="res://config.gd" id="1"]\n[node name="Root" type="Node"]\nscript = ExtResource("1")\nspeed = 3.0\nposition = Vector2(0, 0)\n[node name="Child" type="Node" parent="."]\nhealth = 5\n',
'wrong.tscn':b'[gd_scene format=3]\n[ext_resource type="Script" path="res://other.gd" id="1"]\n[node name="Root" type="Node"]\nscript = ExtResource("1")\nspeed = 3.0\n'}
