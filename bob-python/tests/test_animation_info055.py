import unittest
from animation_info055 import report,request
CASE='[gd_scene load_steps=4 format=3]\n\n[ext_resource type="Animation" path="res://other.tres" id="1"]\n[sub_resource type="Animation" id="Walk"]\nlength = 1.25\nloop_mode = 1\n[sub_resource type="Animation" id="Idle"]\n[sub_resource type="Resource" id="Other"]\nlength = 50\n[node name="Root" type="Node"]\n'
class AnimationInfo(unittest.TestCase):
 def test_sections(self):
  self.assertEqual(request('Pokaż animacje w pliku walk.tscn'),'walk.tscn')
  r=report(CASE)
  self.assertIn('Animation: 2',r);self.assertIn('Walk (wiersz 4): długość 1.25 s; tryb pętla',r);self.assertIn('Idle (wiersz 7): długość brak deklaracji; tryb brak deklaracji',r);self.assertNotIn('50 s',r)
 def test_invalid(self):
  with self.assertRaises(ValueError):report(CASE.replace('length = 1.25','length = 1.25\nlength = 2'))
  self.assertIn('resource (wiersz 3): długość 2 s; tryb ping-pong',report('[gd_resource type="Animation" format=3]\n\n[resource]\nlength = 2.0\nloop_mode = 2\n'))
