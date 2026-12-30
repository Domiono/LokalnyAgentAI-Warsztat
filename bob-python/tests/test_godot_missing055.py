import tempfile,unittest
from pathlib import Path
from agent import Workspace
from godot_missing055 import scan,run,requested
class Missing(unittest.TestCase):
 def test_header_bounds(self):
  self.assertTrue(requested("Sprawdź brakujące zasoby scen Godot"))
  body='\n'.join(['[gd_scene load_steps=3 format=3]','[ext_resource type="Script" path="res://ok.gd" id="1"]','[ext_resource type="Texture2D" uid="uid://a" path="res://missing.png" id="2"]','[node name="Test" type="Node"]','[ext_resource path="res://decoy.png"]'])
  self.assertEqual(scan(body),([(2,'res://ok.gd',False),(3,'res://missing.png',True)],False))
  self.assertEqual(scan('[gd_scene]\n[ext_resource path="res://a" path="res://b"]'),([],True))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'project.godot').write_text('config_version=5');(p/'ok.gd').write_text('extends Node');(p/'a.tscn').write_text(body);(p/'b.tres').write_text('[gd_resource type="Resource"]\n[ext_resource type="Script" path="res://missing.gd" id="1"]\n[resource]')
   result=run(Workspace(d));self.assertIn('Godot: 2 (z UID: 1)',result);self.assertIn('a.tscn:3',result);self.assertIn('b.tres:2',result);self.assertNotIn('decoy.png',result)
