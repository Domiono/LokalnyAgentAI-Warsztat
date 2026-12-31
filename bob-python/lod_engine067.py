"""Experimental, trusted Blender decimation. Must pass measured surface/UV tolerances."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
source,recipe,output=map(Path,sys.argv[sys.argv.index("--")+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads(recipe.read_text())
assert set(r)=={"source_sha256","target"} and r["source_sha256"]==sha(source) and type(r["target"]) is int and 4<=r["target"]<=10000
assert source.resolve().parent==recipe.resolve().parent==output.resolve().parent and not source.is_symlink() and not recipe.is_symlink()
def scene_mesh(path):
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=str(path))
 meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
 assert len(meshes)==1 and len(meshes[0].data.materials)==1
 m=meshes[0]
 assert len(m.data.uv_layers)==1 and all(p.loop_total==3 for p in m.data.polygons)
 return m
def snapshot(o):
 mesh=o.data;uv=mesh.uv_layers.active.data
 pts=[o.matrix_world@v.co for v in mesh.vertices]
 faces=[tuple(p.vertices) for p in mesh.polygons]
 uvs=[tuple(Vector((*uv[i].uv,0)) for i in p.loop_indices) for p in mesh.polygons]
 assert 1<=len(faces)<=20000 and all(len(set(f))==3 for f in faces)
 return pts,faces,uvs,BVHTree.FromPolygons(pts,faces,all_triangles=True)
def bounds(s):
 return Vector(tuple(min(v[i] for v in s[0]) for i in range(3))),Vector(tuple(max(v[i] for v in s[0]) for i in range(3)))
def diff(a,b):
 # Independent continuous sampling within each triangle: vertices, edge midpoints, centroid.
 worst_geom=worst_uv=0.; samples=0
 for face,uv in zip(a[1],a[2]):
  p=[a[0][i] for i in face]
  for w in ((1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(.5,0,.5),(0,.5,.5),(1/3,1/3,1/3)):
   v=sum((p[i]*w[i] for i in range(3)),Vector());u=sum((uv[i]*w[i] for i in range(3)),Vector())
   hit,normal,idx,d=b[3].find_nearest(v)
   assert hit is not None and math.isfinite(d)
   other=[b[0][i] for i in b[1][idx]]
   actual=barycentric_transform(hit,*other,*b[2][idx])
   worst_geom=max(worst_geom,d);worst_uv=max(worst_uv,(actual-u).length);samples+=1
 return worst_geom,worst_uv,samples
m=scene_mesh(source);original=snapshot(m);count=len(original[1]);assert count>r["target"]
lo,hi=bounds(original);diag=(hi-lo).length;assert .001<=diag<=100
bpy.ops.object.select_all(action="DESELECT");m.select_set(True);bpy.context.view_layer.objects.active=m
modifier=m.modifiers.new("bounded LOD","DECIMATE");modifier.decimate_type="COLLAPSE";modifier.ratio=r["target"]/count;modifier.use_collapse_triangulate=True
bpy.ops.object.modifier_apply(modifier=modifier.name)
bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",use_selection=True,export_extras=False,export_yup=True)
new=snapshot(scene_mesh(output));after=len(new[1]);assert 4<=after<=r["target"]<count
nlo,nhi=bounds(new);bbox=max((nlo-lo).length,(nhi-hi).length)/diag
d1,u1,n1=diff(original,new);d2,u2,n2=diff(new,original)
report={"recipe":r,"source_sha256":sha(source),"output_sha256":sha(output),"triangles_before":count,"triangles_after":after,"sample_count":n1+n2,"max_sample_surface_distance_relative":max(d1,d2)/diag,"max_uv_distance":max(u1,u2),"bounds_change_relative":bbox,"blender":bpy.app.version_string}
assert report["max_sample_surface_distance_relative"]<=.02 and report["max_uv_distance"]<=.05 and bbox<=.01,report
(output.parent/"lod_report.json").write_text(json.dumps(report),encoding="utf-8")
print("BOB_LOD_OK",report,flush=True)
