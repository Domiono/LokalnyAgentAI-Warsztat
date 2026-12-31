"""Actual Blender import, welded topology, volume, dimensions, material and UV checks."""
import bpy,bmesh,json,math,sys,zipfile,tempfile
from pathlib import Path
src=Path(sys.argv[sys.argv.index("--")+1])
results={}
for archive in sorted(src.glob("*.zip")):
 with tempfile.TemporaryDirectory() as td:
  with zipfile.ZipFile(archive) as z:
   report=json.loads(z.read("report.json"));path=Path(td)/"model.glb";path.write_bytes(z.read("model.glb"))
  bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
  bpy.ops.import_scene.gltf(filepath=str(path))
  objs=[o for o in bpy.context.scene.objects if o.type=="MESH"];assert len(objs)==1
  o=objs[0];b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=1e-7)
  vol=b.calc_volume(signed=True);assert abs(vol-report["volume_m3"])<1e-8 and vol>0
  assert all(e.is_manifold and e.is_contiguous for e in b.edges)
  assert all(v.is_manifold for v in b.verts)
  assert len(b.faces)==report["triangles"] and len(b.verts)-len(b.edges)+len(b.faces)==2
  dims=[max(v.co[i] for v in b.verts)-min(v.co[i] for v in b.verts) for i in range(3)]
  expected=report["dimensions_m"];assert all(abs(a-c)<1e-6 for a,c in zip(dims,(expected[0],expected[2],expected[1])))
  assert len(o.data.uv_layers)==1 and len(o.data.materials)==1
  mat=o.data.materials[0];assert mat.name.startswith("rgb_"+report["color_srgb"])
  pbr=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
  assert abs(pbr.inputs["Roughness"].default_value-.65)<1e-6 and pbr.inputs["Metallic"].default_value==0
  results[archive.stem]={"faces":len(b.faces),"vertices":len(b.verts),"edges":len(b.edges),"volume":vol,"dimensions":dims,"material":mat.name};b.free()
print("RADIAL_BLENDER",json.dumps(results,sort_keys=True));assert len(results)==5
