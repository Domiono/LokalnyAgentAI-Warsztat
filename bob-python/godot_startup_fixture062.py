FILES={
"project.godot":b'config_version=5\n[application]\nrun/main_scene="res://main.tscn"\n[autoload]\nGlobal="*res://state.gd"\n',
"main.tscn":b'[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://child.tscn" id="1"]\n[node name="Main" type="Node"]\n',
"child.tscn":b'[gd_scene format=3]\n[ext_resource type="Script" path="res://child.gd" id="1"]\n[node name="Child" type="Node"]\n',
"child.gd":b'extends Node\nconst DATA = preload("res://missing.tres")\n',
"state.gd":b'extends "res://missing_base.gd"\n',
"unused.tscn":b'[gd_scene format=3]\n[ext_resource type="Texture2D" path="res://unused_missing.png" id="1"]\n',
}
