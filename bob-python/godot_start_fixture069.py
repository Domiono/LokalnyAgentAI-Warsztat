TARGET="project.godot";OTHER="ready.gd"
FILES={
 TARGET:b'config_version=5\r\n[application]\r\nconfig/name="Synthetic QA"\r\nrun/main_scene="res://old/main.tscn"\r\n[rendering]\r\nrenderer/rendering_method="gl_compatibility"\r\n',
 "scenes/main.tscn":b'[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://ready.gd" id="1"]\n[node name="Main" type="Node"]\nscript=ExtResource("1")\n',
 OTHER:b'extends Node\nfunc _ready():\n\tprint("BOB_START_OK")\n'
}
EXPECTED=FILES[TARGET].replace(b'res://old/main.tscn',b'res://scenes/main.tscn')
ALT={
 TARGET:b'config_version=5\n[application]\nconfig/name="Synthetic QA"\nrun/main_scene="res://main.tscn"\n[autoload]\nSession="*res://old/session.gd"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n',
 "main.tscn":FILES["scenes/main.tscn"],
 OTHER:b'extends Node\nfunc _ready():\n\tprint(Session.value())\n',
 "shared/session.gd":b'extends Node\nfunc value():\n\treturn "BOB_AUTOLOAD_OK"\n'
}
ALT_EXPECTED=ALT[TARGET].replace(b'res://old/session.gd',b'res://shared/session.gd')
GOAL="Gra Godot nie startuje po przeniesieniu sceny, popraw to"
READ="Projekt Godot nie uruchamia się, scena startowa zniknęła, tylko sprawdź"
ALT_GOAL="Projekt Godot nie startuje, brakuje autoload, popraw to"
