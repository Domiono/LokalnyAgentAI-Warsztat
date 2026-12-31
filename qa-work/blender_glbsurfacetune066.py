import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[-1]);out={}
for name in ("before","after"):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(p/(name+".glb")))
 meshes=sorted((o for o in bpy.context.scene.objects if o.type=="MESH"),key=lambda o:o.name)
 material=next(m for m in bpy.data.materials if m.name=="paint")
 # Actual glTF importer uses a Math MULTIPLY node for factor !=1 on packed texture.
 principled=next(n for n in material.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 def factors(socket):
  incoming=socket.links[0].from_node
  if incoming.type=="MATH":
   assert incoming.operation=="MULTIPLY"
   return [i.default_value for i in incoming.inputs if not i.is_linked][:1]
  assert incoming.type=="SEPARATE_COLOR",incoming.type
  return [1.]
 out[name]={"rough":factors(principled.inputs["Roughness"]),"metal":factors(principled.inputs["Metallic"]),"geometry":[[[round(x,7) for x in o.matrix_world@v.co] for v in o.data.vertices] for o in meshes],"uv":[[[round(x,7) for x in u.uv] for u in o.data.uv_layers.active.data] for o in meshes],"faces":sum(len(o.data.polygons) for o in meshes),"images":sorted((list(i.size) for i in bpy.data.images))}
assert out["before"]["geometry"]==out["after"]["geometry"] and out["before"]["uv"]==out["after"]["uv"]
assert out["before"]["rough"]==out["before"]["metal"]==[1]
assert abs(out["after"]["rough"][0]-.25)<1e-6 and abs(out["after"]["metal"][0]-.8)<1e-6
print("PROOF",json.dumps({k:{a:b for a,b in v.items() if a not in ("geometry","uv")} for k,v in out.items()}))
