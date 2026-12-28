"""Bundled trusted renderer, run by Blender only; never executes recipe code."""
import sys, json, math, os, random
from pathlib import Path
import bpy
from mathutils import Vector
from array import array
sys.path.insert(0,str(Path(__file__).resolve().parent))
from creative_recipe import validate_recipe
args=sys.argv[sys.argv.index("--")+1:]
if len(args)!=2:raise ValueError("recipe and output required")
recipe=validate_recipe(json.loads(Path(args[0]).read_text(encoding="utf-8")))
out=Path(args[1]).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
scene=bpy.context.scene
asset=[];materials={}
N=256
def clamp(x):return max(0,min(1,x))
def pattern(kind,x,y):
    # Periodic procedural texture in UV space; deterministic, no network/stock assets.
    u=2*math.pi*x/N;v=2*math.pi*y/N
    small=math.sin(31*u+17*v)*math.cos(19*u-29*v)
    broad=math.sin(3*u+math.sin(2*v))*math.cos(5*v-2*u)
    if kind=="wood":
        warp=1.0*math.sin(3*u)+.45*math.sin(7*u+v)+.2*math.sin(19*u+3*v)
        grain=math.sin(37*v+warp)
        fine=math.sin(91*v+warp*2)*math.cos(3*u+v)
        speck=((int(x)*73856093 ^ int(y)*19349663)&255)/255-.5
        return .5+.14*broad+.12*grain+.07*fine+.035*small+.035*speck
    if kind=="stone":return .5+.17*broad+.13*math.sin(11*u+7*v)*math.cos(9*v-8*u)+.13*small
    if kind=="metal":return .5+.08*broad+.08*math.sin(64*v)+.03*small
    if kind=="fabric":return .5+.22*math.sin(64*u)*math.sin(64*v)+.08*small
    return .5
def image(name,values,noncolor=False):
    im=bpy.data.images.new(name,width=N,height=N,alpha=True)
    if noncolor:im.colorspace_settings.name="Non-Color"
    im.pixels.foreach_set(values);im.update()
    im.filepath_raw=str(out/(name+".png"));im.file_format="PNG";im.save();im.pack()
    return im
for m in recipe["materials"]:
    mat=bpy.data.materials.new(m["id"]);mat.use_nodes=True;mat.diffuse_color=(*m["color"],1)
    nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*m["color"],1);bs.inputs["Roughness"].default_value=m["roughness"];bs.inputs["Metallic"].default_value=m["metallic"]
    if m["texture"]!="solid":
        rgba=array("f");normal=array("f")
        heights=[[pattern(m["texture"],x,y) for x in range(N)] for y in range(N)]
        for y in range(N):
            for x in range(N):
                h=heights[y][x];factor=.7+.6*h
                rgba.extend([clamp(c*factor) for c in m["color"]]+[1])
                dx=(heights[y][(x+1)%N]-heights[y][(x-1)%N])*.22;dy=(heights[(y+1)%N][x]-heights[(y-1)%N][x])*.22
                length=math.sqrt(dx*dx+dy*dy+1);normal.extend([.5-.5*dx/length,.5-.5*dy/length,.5+.5/length,1])
        tex=nodes.new("ShaderNodeTexImage");tex.image=image(m["id"]+"_basecolor",rgba);links.new(tex.outputs["Color"],bs.inputs["Base Color"])
        norm=nodes.new("ShaderNodeTexImage");norm.image=image(m["id"]+"_normal",normal,True)
        n=nodes.new("ShaderNodeNormalMap");n.inputs["Strength"].default_value=.35;links.new(norm.outputs["Color"],n.inputs["Color"]);links.new(n.outputs["Normal"],bs.inputs["Normal"])
    materials[m["id"]]=mat
for p in recipe["parts"]:
    shape=p["shape"]
    if shape=="box":bpy.ops.mesh.primitive_cube_add(size=2)
    elif shape=="cylinder":bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1,depth=2)
    elif shape=="sphere":bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1)
    elif shape=="cone":bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=1,radius2=0,depth=2)
    else:bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=12,major_radius=.75,minor_radius=.25)
    obj=bpy.context.object;obj.name=p["name"];obj.dimensions=p["size"]
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if p["bevel"]>0 and shape in ("box","cylinder","cone"):
        mod=obj.modifiers.new("Edge finish","BEVEL");mod.width=p["bevel"];mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.location=p["position"];obj.rotation_euler=[math.radians(x) for x in p["rotation"]]
    obj.data.materials.append(materials[p["material"]])
    if shape!="box":
        for face in obj.data.polygons:face.use_smooth=True
    asset.append(obj)
bpy.context.view_layer.update()
corners=[o.matrix_world@Vector(c) for o in asset for c in o.bound_box]
lo=Vector(tuple(min(v[i] for v in corners) for i in range(3)));hi=Vector(tuple(max(v[i] for v in corners) for i in range(3)))
# Ground and center the model as a coherent asset.
offset=Vector((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z))
for o in asset:o.location+=offset
bpy.context.view_layer.update()
size=hi-lo;center=Vector((0,0,size.z/2));radius=max(size)*1.0
tris=sum(sum(max(0,len(p.vertices)-2) for p in obj.data.polygons) for obj in asset)
if not 0<tris<=150000:raise ValueError("Triangle budget exceeded")
bpy.ops.object.select_all(action="DESELECT")
for obj in asset:obj.select_set(True)
bpy.context.view_layer.objects.active=asset[0]
bpy.ops.export_scene.gltf(filepath=str(out/"model.glb"),export_format="GLB",use_selection=True,export_apply=True)
# Scene in .blend contains model only, plus preview studio on another collection.
preview=bpy.data.collections.new("Preview Studio");scene.collection.children.link(preview)
def studio(obj):
    for col in list(obj.users_collection):col.objects.unlink(obj)
    preview.objects.link(obj)
    return obj
bpy.ops.mesh.primitive_plane_add(size=max(10,radius*6),location=(0,0,-.015))
floor=studio(bpy.context.object);floor.name="Preview floor";mat=bpy.data.materials.new("Studio floor");mat.diffuse_color=(.11,.12,.14,1);floor.data.materials.append(mat)
def point(obj,target):obj.rotation_euler=(target-obj.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=center+Vector((1.65,-2.05,1.3))*radius)
cam=studio(bpy.context.object);point(cam,center);cam.data.type="ORTHO";scene.camera=cam
bpy.context.view_layer.update()
camera_local=[cam.matrix_world.inverted()@(o.matrix_world@Vector(c)) for o in asset for c in o.bound_box]
cam.data.ortho_scale=1.18*max(2*max(abs(v.x) for v in camera_local),2*max(abs(v.y) for v in camera_local)*720/540)
for pos,power,sz in [((1,-3,4),950,4),((-3,-1,2),450,3),((2,3,3),650,3)]:
    bpy.ops.object.light_add(type="AREA",location=center+Vector(pos)*radius)
    light=studio(bpy.context.object);light.data.energy=power*radius*radius;light.data.shape="DISK";light.data.size=sz*radius;point(light,center)
scene.world.color=(.18,.18,.18)
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=720;scene.render.resolution_y=540;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.filepath=str(out/"preview.png")
scene.render.threads_mode="FIXED";scene.render.threads=4
bpy.ops.wm.save_as_mainfile(filepath=str(out/"model.blend"))
bpy.ops.render.render(write_still=True)
report={"name":recipe["name"],"objects":len(asset),"triangles":tris,"materials":len(materials),"dimensions_m":[round(x,4) for x in size],"texture_files":sorted(p.name for p in out.glob("*.png") if p.name!="preview.png"),"blender_version":bpy.app.version_string}
(out/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("CREATIVE_GENERATION_PASS",report,flush=True)
