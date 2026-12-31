import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index("--")+1])
def read_model(path):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(path))
 result={}
 for obj in bpy.context.scene.objects:
  if obj.type!="MESH":continue
  mesh=obj.data;uv=mesh.uv_layers.active.data
  faces=[]
  for face in mesh.polygons:
   corners=[]
   for j in face.loop_indices:
    coord=mesh.vertices[mesh.loops[j].vertex_index].co;tex=uv[j].uv
    corners.append((tuple(round(x,6) for x in coord),tuple(round(x,6) for x in tex)))
   faces.append(tuple(corners))
  result[obj.name]=sorted(faces)
 assert any(n.type=="TEX_IMAGE" for n in bpy.data.materials["wood"].node_tree.nodes)
 return result
before=read_model(p/"original.glb");after=read_model(p/"bound.glb");assert before==after
print("INDEX_EXACT_IMPORT_PASS",json.dumps({"meshes":len(before),"triangles":sum(len(v) for v in before.values()),"expanded_corners_uv_unchanged":True,"texture_link":True}))
