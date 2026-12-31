"""Synthetic local Godot scene metadata with repeated resource aliases (no rendering)."""
def files():
 fs={'project.godot':b'config_version=5\n','assets/shared/model.glb':b'Synthetic file; existence only.\n','assets/maps/base.png':b'Synthetic file; existence only.\n'}
 for i in range(30):
  lines=['[gd_scene load_steps=95 format=3]']
  for j in range(96):
   ref=('res://assets/shared/model.glb','res://assets/maps/base.png','res://assets/maps/missing.png','res://assets/shared/absent.glb','uid://unknown','res://assets/token_fixture.png')[j%6]
   uid=' uid="uid://a"' if j%12==2 else ''
   lines.append(f'[ext_resource type="Resource"{uid} path="{ref}" id="{j+1}"]')
  lines+=['[node name="Test" type="Node"]','[ext_resource path="res://decoy.png"]']
  fs[f'scenes/scene{i:02}.tscn']=('\n'.join(lines)+'\n').encode()
 return fs
if __name__=='__main__':
 import sys
 from pathlib import Path
 p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
 for n,b in files().items():
  f=p/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
