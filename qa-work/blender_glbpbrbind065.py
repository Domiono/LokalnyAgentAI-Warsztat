import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index("--")+1])
def read_model(path):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(path))
 return {o.name:{"verts":[tuple(round(c,7) for c in v.co) for v in o.data.vertices],"poly":[tuple(poly.vertices) for poly in o.data.polygons],"material":o.data.materials[0].name} for o in bpy.context.scene.objects if o.type=="MESH"}
before=read_model(p/"original.glb");after=read_model(p/"bound.glb");assert before==after
m=bpy.data.materials["paint"];nodes=m.node_tree.nodes
imgs=[n for n in nodes if n.type=="TEX_IMAGE"];assert len(imgs)>=3
principled=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
assert principled.inputs["Base Color"].is_linked and principled.inputs["Normal"].is_linked
assert principled.inputs["Roughness"].is_linked and principled.inputs["Metallic"].is_linked
data={"meshes":len(before),"geometry_unchanged":before==after,"image_nodes":len(imgs),"baseColor_link":True,"normal_link":True,"roughness_link":True,"metallic_link":True,"other_untouched":not any(n.type=="TEX_IMAGE" for n in bpy.data.materials["other"].node_tree.nodes)}
assert data["other_untouched"]; print("PBR_IMPORT_PASS",json.dumps(data,sort_keys=True))
