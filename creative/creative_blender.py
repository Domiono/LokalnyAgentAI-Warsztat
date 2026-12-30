"""Bundled trusted renderer, run by Blender only; never executes recipe code."""
import sys, json, math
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
# Keep the preview and export in sync. All textures use one UV layer.
N = 256
PERIOD_METRES = {"wood": (1.7, .36), "stone": (.72, .72), "metal": (.55, .4),
                 "fabric": (.36, .36), "solid": (1, 1)}
surface = {m["id"]: m["texture"] for m in recipe["materials"]}
if len({key.casefold() for key in surface}) != len(surface):
    raise ValueError("Material names must differ on case-insensitive filesystems")


def box_uv(obj, kind, variant):
    """Match the grain to the length of each face, at consistent world scale."""
    mesh = obj.data
    layer = mesh.uv_layers.active or mesh.uv_layers.new()
    u_period, v_period = PERIOD_METRES[kind]
    shift_u = (variant * .382) % 1
    shift_v = (variant * .618) % 1
    for face in mesh.polygons:
        normal_axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = sorted((i for i in range(3) if i != normal_axis),
                      key=lambda i: -obj.dimensions[i])
        orientation = 1 if (u + 1) % 3 == v else -1
        direction = orientation * (1 if face.normal[normal_axis] > 0 else -1)
        for loop_index in face.loop_indices:
            vertex = mesh.vertices[mesh.loops[loop_index].vertex_index]
            layer.data[loop_index].uv = (vertex.co[u] / u_period + shift_u,
                                         vertex.co[v] / v_period * direction + shift_v)


def clamp(x):
    return max(0, min(1, x))


def pattern(kind, x, y):
    """Periodic, locally generated surface details, with no external assets."""
    u, v = math.tau * x / N, math.tau * y / N
    small = math.sin(31*u + 17*v) * math.cos(19*u - 29*v)
    broad = math.sin(3*u + math.sin(2*v)) * math.cos(5*v - 2*u)
    grit = ((x * 73856093 ^ y * 19349663) & 255) / 255 - .5
    if kind == "wood":
        # Elongated growth lines deviate around occasional, irregular knots.
        # Squared circular distances repeat cleanly on both UV axes.
        warp = 3.2*math.sin(2*u + v) + .6*math.sin(7*u - v) + .16*math.sin(11*u + 3*v)
        knots = 0.0
        for ku, kv, size in ((1.38, 1.82, 1.0), (4.72, 4.93, .73), (3.4, .34, .6)):
            dx = math.sin((u - ku) / 2) * 2.8 / size
            dy = math.sin((v - kv) / 2) * 1.34 / size
            near = dx*dx + dy*dy
            if near < .48:
                warp -= 28*dy*math.exp(-near*17)
                knots += math.exp(-near*260) * (.66 + .24*math.sin(88*math.sqrt(near)))
        grain = 26*v + 2.8*math.sin(5*v + .23*math.sin(2*u)) + warp
        growth = (1 + math.sin(grain + .7*math.sin(4*v + math.cos(u)))) * .5
        fibers = math.sin(75*v + 2.4*warp) * math.cos(2*u + 4*v)
        cuts = .18 + .10*math.cos(3*u + math.sin(2*v)) + .065*math.sin(11*v)
        return clamp(.55 + .085*broad - cuts*growth**4 + .1*fibers + .11*grit - knots*.64)
    if kind == "stone":
        return .5 + .16*broad + .12*math.sin(11*u + 7*v)*math.cos(9*v - 8*u) + .16*small + .22*grit
    if kind == "metal":
        return .5 + .05*broad + .065*math.sin(64*v + .13*math.cos(u)) + .07*grit
    if kind == "fabric":
        return .5 + .22*math.sin(64*u)*math.sin(64*v) + .08*small + .07*grit
    return .5


def image(name, values, noncolor=False):
    im = bpy.data.images.new(name, width=N, height=N, alpha=True)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(values)
    im.update()
    # Pack directly from the generated pixels. Never put absolute user paths
    # in the image datablock, even temporarily: Blender saves fixed-width fields.
    relative = "//" + name + ".png"
    im.filepath_raw = relative
    im.file_format = "PNG"
    im.pack()
    for packed in im.packed_files:
        packed.filepath = relative
    encoded = im.packed_file.data
    if not encoded.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Blender did not encode a PNG texture")
    (out / (name + ".png")).write_bytes(encoded)
    return im


for m in recipe["materials"]:
    mat = bpy.data.materials.new(m["id"])
    mat.use_nodes = True
    mat.diffuse_color = (*m["color"], 1)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bs = nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*m["color"], 1)
    bs.inputs["Roughness"].default_value = m["roughness"]
    bs.inputs["Metallic"].default_value = m["metallic"]
    if m["texture"] != "solid":
        rgba, normal, orm = array("f"), array("f"), array("f")
        heights = [[pattern(m["texture"], x, y) for x in range(N)] for y in range(N)]
        for y in range(N):
            for x in range(N):
                height = heights[y][x]
                factor = .61 + .78*height
                rgba.extend([clamp(c*factor) for c in m["color"]] + [1])
                dx = (heights[y][(x+1) % N] - heights[y][(x-1) % N]) * .47
                dy = (heights[(y+1) % N][x] - heights[(y-1) % N][x]) * .47
                length = math.sqrt(dx*dx + dy*dy + 1)
                normal.extend([.5-.5*dx/length, .5-.5*dy/length, .5+.5/length, 1])
                # ORM stores linear data. Red is neutral: no fabricated ambient occlusion.
                roughness = clamp(m["roughness"] + (.5 - height)*.37)
                orm.extend([1, roughness, m["metallic"], 1])
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image(m["id"] + "_basecolor", rgba)
        tex.location = (-750, 450)
        links.new(tex.outputs["Color"], bs.inputs["Base Color"])
        norm = nodes.new("ShaderNodeTexImage")
        norm.image = image(m["id"] + "_normal", normal, True)
        norm.location = (-750, -250)
        n = nodes.new("ShaderNodeNormalMap")
        n.location = (-370, -250)
        n.inputs["Strength"].default_value = .6
        links.new(norm.outputs["Color"], n.inputs["Color"])
        links.new(n.outputs["Normal"], bs.inputs["Normal"])
        packed = nodes.new("ShaderNodeTexImage")
        packed.image = image(m["id"] + "_orm", orm, True)
        packed.location = (-750, 100)
        separate = nodes.new("ShaderNodeSeparateColor")
        separate.mode = "RGB"
        separate.location = (-370, 100)
        links.new(packed.outputs["Color"], separate.inputs[0])
        links.new(separate.outputs[1], bs.inputs["Roughness"])
        links.new(separate.outputs[2], bs.inputs["Metallic"])
    materials[m["id"]] = mat
for variant, p in enumerate(recipe["parts"]):
    shape=p["shape"]
    if shape=="box":bpy.ops.mesh.primitive_cube_add(size=2)
    elif shape=="cylinder":bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1,depth=2)
    elif shape=="sphere":bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1)
    elif shape=="cone":bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=1,radius2=0,depth=2)
    else:bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=12,major_radius=.75,minor_radius=.25)
    obj=bpy.context.object;obj.name=p["name"];obj.dimensions=p["size"]
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if shape == "box":
        box_uv(obj, surface[p["material"]], variant)
    if p["bevel"]>0 and shape in ("box","cylinder","cone"):
        mod=obj.modifiers.new("Edge finish","BEVEL");mod.width=p["bevel"];mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.location=p["position"];obj.rotation_euler=[math.radians(x) for x in p["rotation"]]
    obj.data.materials.append(materials[p["material"]])
    if shape!="box":
        # Blend curved walls, but preserve flat end caps on posts.
        for face in obj.data.polygons:
            face.use_smooth = shape in ("sphere", "torus") or abs(face.normal.z) < .9999
    asset.append(obj)
bpy.context.view_layer.update()
# Use actual mesh points so tilted cylinders and spheres also rest on the ground.
corners=[o.matrix_world @ vertex.co for o in asset for vertex in o.data.vertices]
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
bpy.ops.mesh.primitive_plane_add(size=max(10,radius*6),location=(0,0,-.00005))
floor=studio(bpy.context.object);floor.name="Preview floor";mat=bpy.data.materials.new("Studio floor");mat.diffuse_color=(.11,.12,.14,1);floor.data.materials.append(mat)
def point(obj,target):obj.rotation_euler=(target-obj.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=center+Vector((1.65,-2.05,1.3))*radius)
cam=studio(bpy.context.object);point(cam,center);cam.data.type="ORTHO";cam.data.clip_start=.001;scene.camera=cam
bpy.context.view_layer.update()
camera_local=[cam.matrix_world.inverted()@(o.matrix_world@Vector(c)) for o in asset for c in o.bound_box]
cam.data.ortho_scale=1.18*max(2*max(abs(v.x) for v in camera_local),2*max(abs(v.y) for v in camera_local)*720/540)
for pos,power,sz in [((-2,-3,4),820,2.4),((3,-1,2),275,3),((2,3,3),590,2.8)]:
    bpy.ops.object.light_add(type="AREA",location=center+Vector(pos)*radius)
    light=studio(bpy.context.object);light.data.energy=power*radius*radius;light.data.shape="DISK";light.data.size=sz*radius;point(light,center)
scene.world.color=(.18,.18,.18)
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=2
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.035
scene.cycles.adaptive_min_samples=12
scene.render.resolution_x=720;scene.render.resolution_y=540;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.filepath="//preview.png"
scene.render.threads_mode="FIXED";scene.render.threads=4
# Cycles includes the absolute .blend filename as a PNG text field by default.
scene.render.use_stamp_filename=False
scene.render.use_stamp_hostname=False
# The default Shading workspace stores a file browser pointed at the user's
# home. First replace the whole field, then set the portable project directory.
for screen in bpy.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type == "FILE_BROWSER" and space.params:
                params = space.params
                params.directory = b"/" * max(2, len(params.directory))
                params.directory = b"//"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"model.blend"),relative_remap=False)
scene.render.filepath=str(out/"preview.png")
bpy.ops.render.render(write_still=True)
report={"name":recipe["name"],"objects":len(asset),"triangles":tris,"materials":len(materials),"dimensions_m":[round(x,4) for x in size],"texture_files":sorted(p.name for p in out.glob("*.png") if p.name!="preview.png"),"blender_version":bpy.app.version_string}
(out/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("CREATIVE_GENERATION_PASS",report,flush=True)
