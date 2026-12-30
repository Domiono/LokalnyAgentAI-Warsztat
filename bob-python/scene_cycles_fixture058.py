def scene(*refs):
 return '[gd_scene format=3]\n'+''.join(f'[ext_resource type="PackedScene" path="res://{p}" id="{i+1}"]\n' for i,p in enumerate(refs))+'\n[node name="Root" type="Node"]\n'
FILES={'project.godot':'config_version=5\n','a.tscn':scene('b.tscn'),'b.tscn':scene('a.tscn'),'self.tscn':scene('self.tscn'),'alone.tscn':scene('not_here.tscn')}
