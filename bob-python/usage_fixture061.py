"""Artificial Godot reverse reference fixture, one path, decoys."""
from crop_fixture061 import fixture
FILES={
 "project.godot":b"[application]\nconfig/name=\"QA\"\n",
 "textures/a.png":fixture(3),
 "textures/ab.png":fixture(3),
 "controller.gd":b'extends Node\nconst Icon = preload("res://textures/a.png")\n# const Decoy = preload("res://textures/a.png")\nconst Other = preload("res://textures/ab.png")\n',
 "scene.tscn":b'[gd_scene format=3]\n\n[ext_resource type="Texture2D" path="res://textures/a.png" id="1_icon"]\n[ext_resource type="Texture2D" path="res://textures/ab.png" id="2_other"]\n\n[node name="QA" type="Node"]\n',
 "material.tres":b'[gd_resource type="StandardMaterial3D" format=3]\n\n[ext_resource type="Texture2D" uid="uid://qa" path="res://textures/a.png" id="1_icon"]\n\n[resource]\n',
 "secret/ignored.gd":b'const Hidden=preload("res://textures/a.png")\n',
}
