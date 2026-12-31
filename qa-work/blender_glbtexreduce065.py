import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index("--")+1])
def read_model(path):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(path))
 geom={o.name:{"verts":[tuple(round(c,7) for c in v.co) for v in o.data.vertices],"poly":[tuple(poly.vertices) for poly in o.data.polygons],"material":o.data.materials[0].name} for o in bpy.context.scene.objects if o.type=="MESH"}
 nodes=bpy.data.materials["paint"].node_tree.nodes;imgs=[n for n in nodes if n.type=="TEX_IMAGE"]
 dims=[tuple(n.image.size[:]) for n in imgs]
 assert len(imgs)>=3
 principled=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
 assert all(principled.inputs[name].is_linked for name in ("Base Color","Normal","Roughness","Metallic"))
 return geom,dims
before,b_dims=read_model(p/"original.glb");after,a_dims=read_model(p/"bound.glb")
assert before==after and set(b_dims)=={(32,32)} and set(a_dims)=={(16,16)} and len(b_dims)==len(a_dims)
print("TEXTURE_REDUCE_IMPORT_PASS",json.dumps({"meshes":len(before),"geometry_unchanged":True,"image_nodes":len(b_dims),"original":b_dims,"resized":a_dims}))
