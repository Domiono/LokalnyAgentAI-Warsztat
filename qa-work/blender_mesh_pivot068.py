"""Actual Blender GLB imports: reference world vertices, origin and material preserved."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
src=Path(sys.argv[sys.argv.index("--")+1])
def load(path):
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=str(path));bpy.context.view_layer.update()
 objs={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"};assert set(objs)=={"klapa","kopia"}
 return objs
def vertices(o):return [o.matrix_world@v.co for v in o.data.vertices]
def nearest(a,b):return max(min((x-y).length for y in b) for x in a)
old=load(src/"original.glb");reference={k:vertices(v) for k,v in old.items()};results={}
for name,label in (("left","klapa"),("bottom","kopia")):
 objs=load(src/(name+".glb"));report=json.loads((src/(name+".json")).read_text());o=objs[label]
 err=max(max(nearest(reference[k],vertices(v)),nearest(vertices(v),reference[k])) for k,v in objs.items())
 assert err<2e-6
 x,y,z=report["new_pivot_world_m"];assert (o.matrix_world.translation-Vector((x,-z,y))).length<2e-6
 for v in objs.values():
  assert len(v.data.materials)==1 and v.data.materials[0].name.startswith("wood")
  nodes=v.data.materials[0].node_tree.nodes;im=[n.image for n in nodes if n.type=="TEX_IMAGE"];assert len(im)==1 and tuple(im[0].size)==(128,128)
  assert len(v.data.uv_layers)==1
 results[name]={"actual_world_error_m":err,"origin":list(o.matrix_world.translation),"material":o.data.materials[0].name,"embedded_image":tuple(im[0].size)}
print("BLENDER_PIVOT",json.dumps(results,sort_keys=True))
