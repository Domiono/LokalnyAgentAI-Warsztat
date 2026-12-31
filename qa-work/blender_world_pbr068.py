"""Actual Blender material/UV import, selected part instance only, world tile metric."""
import bpy,sys,json,math
from pathlib import Path
src=Path(sys.argv[sys.argv.index("--")+1])
results={}
for path in sorted(src.glob("*.glb")):
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=str(path))
 bpy.context.view_layer.update()
 objs={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"};assert set(objs)=={"panel","drugi"}
 name=path.stem
 if name=="original":
  assert all(o.data.materials[0].name.startswith("szary") for o in objs.values());continue
 other="drugi" if name=="panel" else "panel";o=objs[name];mat=o.data.materials[0];assert mat.name.startswith("bob_world_pbr_") and objs[other].data.materials[0].name.startswith("szary")
 pbr=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
 assert all(pbr.inputs[x].is_linked for x in ("Base Color","Normal","Roughness","Metallic"))
 textures=[n for n in mat.node_tree.nodes if n.type=="TEX_IMAGE"];print("TEX",[(n.name,n.image.name,tuple(n.image.size)) for n in textures]);assert len({n.image.name for n in textures})==3 and all(tuple(n.image.size)==(16,16) for n in textures)
 uv=o.data.uv_layers.active.data;bounds=[max(v.uv[k] for v in uv)-min(v.uv[k] for v in uv) for k in range(2)]
 goal=.25 if name=="panel" else .4;expected=(8,6) if name=="panel" else (2.5,2.5);assert all(abs(a-b)<1e-6 for a,b in zip(bounds,expected))
 wm=o.matrix_world;v=[wm@x.co for x in o.data.vertices];worlddims=[max(x[k] for x in v)-min(x[k] for x in v) for k in range(3)]
 # Blender maps glTF XY to XZ; actual imported metric.
 assert abs(worlddims[0]/bounds[0]-goal)<1e-6 and abs(worlddims[2]/bounds[1]-goal)<1e-6
 results[name]={"part":name,"other":other,"world_dimensions_m":worlddims,"uv_span":bounds,"tile_m":goal,"pbr_textures":len(textures),"other_material":objs[other].data.materials[0].name}
 print(name,results[name],flush=True)
print("WORLD_PBR_BLENDER",json.dumps(results,sort_keys=True));assert set(results)=={"panel","drugi"}
