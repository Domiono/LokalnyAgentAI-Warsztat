"""Bundled trusted Blender script. No external asset URLs or executable recipe fields."""
import bpy,hashlib,json,math,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
if len(args)!=3:raise ValueError("model, recipe, output")
model,recipe_path,out=map(Path,args);out=out.resolve(strict=True)
if model.resolve().parent!=out or recipe_path.resolve().parent!=out or model.is_symlink() or recipe_path.is_symlink():raise ValueError("staging")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads(recipe_path.read_text(encoding="utf-8"))
views={"front":(0,-1,.1),"back":(0,1,.1),"left":(-1,0,.1),"right":(1,0,.1),"top":(0,0,1),"threequarter":(1,-1,.65)}
lights={"studio":((1.,.95,.9),(0.85,.92,1.),(1.,1.,1.),1.),"warm":((1.,.65,.35),(0.65,.8,1.),(1.,.8,.55),.9),"soft":((.9,.95,1.),(.9,.95,1.),(1.,1.,1.),.65)}
keys={"version","source_sha256","camera","lighting","width","height","samples"}
is_hdri=r.get("version")==2
if r["source_sha256"]!=sha(model) or r["camera"] not in views or (r["width"],r["height"],r["samples"])!=(512,512,48):raise ValueError("recipe")
if is_hdri:
 if set(r)!=keys|{"hdri_sha256","hdri_size"} or r["lighting"]!="hdri":raise ValueError("environment recipe")
 envfile=out/"environment.hdr"
 if envfile.is_symlink() or envfile.resolve().parent!=out or not envfile.is_file() or sha(envfile)!=r["hdri_sha256"]:raise ValueError("environment")
else:
 if set(r)!=keys or r["version"]!=1 or r["lighting"] not in lights:raise ValueError("recipe")
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(model))
scene=bpy.context.scene;objs=[o for o in scene.objects if o.type=="MESH"]
tri=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs)
if not objs or not 1<=tri<=20000:raise ValueError("triangles")
pts=[o.matrix_world@o.data.vertices[i].co for o in objs for i in {loop.vertex_index for loop in o.data.loops}]
lo=Vector((min(p[i] for p in pts) for i in range(3)));hi=Vector((max(p[i] for p in pts) for i in range(3)));center=(lo+hi)/2;diag=(hi-lo).length
if not .001<=diag<=200 or any(abs(v)>100 for v in (*lo,*hi)):raise ValueError("bounds")
assert all(img.packed_file is not None or img.source=="GENERATED" for img in bpy.data.images if img.users>0 and img.type=="IMAGE"),"external image"
# Matte floor, studio environment and perspective framing at a scaled distance.
bpy.ops.mesh.primitive_plane_add(size=diag*100,location=(center.x,center.y,lo.z-diag*.012));floor=bpy.context.object
mat=bpy.data.materials.new("neutral studio floor");mat.use_nodes=True;mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.24,.24,.24,1);mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.82;floor.data.materials.append(mat)
direction=Vector(views[r["camera"]]).normalized();rot=(-direction).to_track_quat("-Z","Y")
bpy.ops.object.camera_add(location=center+direction*diag*2.7);cam=bpy.context.object;cam.rotation_euler=rot.to_euler();cam.data.lens=45;cam.data.clip_start=max(.0001,diag*.001);cam.data.clip_end=max(1,diag*150);scene.camera=cam
right=rot@Vector((1,0,0));up=rot@Vector((0,1,0));tan_half=math.tan(cam.data.angle/2)
distance=max(diag*.8,max((p-center).dot(direction)+1.32*max(abs((p-center).dot(right)),abs((p-center).dot(up)))/tan_half for p in pts))
cam.location=center+direction*distance
from bpy_extras.object_utils import world_to_camera_view
scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
bpy.context.view_layer.update()
projections=[world_to_camera_view(scene,cam,p) for p in pts]
coverage=[min(p.x for p in projections),min(p.y for p in projections),max(p.x for p in projections),max(p.y for p in projections)]
if min(coverage[:2])<.05 or max(coverage[2:])>.95 or max(coverage[2]-coverage[0],coverage[3]-coverage[1])<.4:raise ValueError("camera fit")
environment_actual=None
scene.world=bpy.data.worlds.new("neutral studio world");scene.world.use_nodes=True
if is_hdri:
 envimg=bpy.data.images.load(str(envfile),check_existing=False)
 if list(envimg.size)!=r["hdri_size"]:raise ValueError("environment size")
 nt=scene.world.node_tree;tex=nt.nodes.new("ShaderNodeTexEnvironment");tex.image=envimg;tex.projection="EQUIRECTANGULAR"
 bg=nt.nodes.get("Background");bg.inputs[1].default_value=1.0;nt.links.new(tex.outputs["Color"],bg.inputs["Color"])
 environment_actual={"environment_sha256":sha(envfile),"environment_size":list(envimg.size),"lighting_actual":"HDRI"}
else:
 colors=lights[r["lighting"]]
 for offset,energy,size,color in [((2,-3,4),330,3,colors[0]),((-3,-1,2),140,4,colors[1]),((1,3,3),220,2,colors[2])]:
  bpy.ops.object.light_add(type="AREA",location=center+Vector(offset)*diag)
  light=bpy.context.object;light.rotation_euler=(center-light.location).to_track_quat("-Z","Y").to_euler();light.data.energy=energy*diag*diag*colors[3];light.data.shape="DISK";light.data.size=size*diag;light.data.color=color
 scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.22,.22,.22,1);scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.5
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB";scene.render.image_settings.color_depth="8";scene.render.film_transparent=False;scene.render.filepath=str(out/"image.png")
bpy.ops.render.render(write_still=True)
image=out/"image.png"
report={"recipe":r,"source_sha256":sha(model),"image_sha256":sha(image),"triangles":tri,"engine":"CYCLES","device":"CPU","blender_version":bpy.app.version_string,"camera_actual":list(cam.location),"subject_frame_bounds":coverage,"asset_dims_m":list(hi-lo),"asset_images":len([im for im in bpy.data.images if im.users>0 and im.type=="IMAGE"]),"note":"Rendered original static GLB with its imported materials; neutral studio floor/lights; not a photograph."}
if environment_actual:report.update(environment_actual)
(out/"report.json").write_text(json.dumps(report),encoding="utf-8")
print("BOB_SCENE_RENDER_PASS",tri,report["image_sha256"],flush=True)
