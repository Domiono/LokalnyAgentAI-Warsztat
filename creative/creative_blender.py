"""Bundled trusted renderer, run by Blender only; never executes recipe code."""
import sys, json, math
from pathlib import Path
import bpy
from mathutils import Vector
from array import array
sys.path.insert(0,str(Path(__file__).resolve().parent))
from creative_recipe import validate_recipe
from surface_detail059 import SurfaceDetail
args=sys.argv[sys.argv.index("--")+1:]
if len(args) not in (2,4):raise ValueError("recipe and output required")
override = None
if len(args)==4:
    from surface_detail059 import KINDS
    if args[2] not in KINDS or args[3] not in ("256","512"):
        raise ValueError("Invalid local PBR request")
    override={"kind":args[2], "resolution":int(args[3])}
recipe=validate_recipe(json.loads(Path(args[0]).read_text(encoding="utf-8")))
out=Path(args[1]).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
scene=bpy.context.scene
asset=[];materials={}
# Keep the preview and export in sync. All textures use one UV layer.
N = 256
PERIOD_METRES = {"wood": (1.7, .36), "stone": (.72, .72), "metal": (.55, .4),
                 "fabric": (.36, .36), "solid": (1, 1), "brick": (1.56, 1.56),
                 "asphalt": (.65, .65), "concrete": (.95, .95), "sand": (.52, .52)}
surface = {m["id"]: m["texture"] for m in recipe["materials"]}
if len({key.casefold() for key in surface}) != len(surface):
    raise ValueError("Material names must differ on case-insensitive filesystems")


if override:
    first = recipe["materials"][0]
    if first["texture"] == "solid":
        raise ValueError("No UV surface for this material")
    surface[first["id"]] = override["kind"]


def box_uv(obj, kind, variant, center):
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
            if kind == "brick":
                # Keep mortar courses aligned on adjacent upright panels.
                a, b = [axis for axis in range(3) if axis != normal_axis]
                sign = (1 if (a+1)%3 == b else -1)*(1 if face.normal[normal_axis] > 0 else -1)
                layer.data[loop_index].uv = ((vertex.co[a]+center[a])*sign/u_period,
                                             (vertex.co[b]+center[b])/v_period)
                continue
            layer.data[loop_index].uv = (vertex.co[u] / u_period + shift_u,
                                         vertex.co[v] / v_period * direction + shift_v)


def clamp(x):
    return max(0, min(1, x))


def cylinder_uv(obj, kind, variant):
    """Wrap the side by whole turns with a single seam and flat end caps."""
    mesh = obj.data
    layer = mesh.uv_layers.active or mesh.uv_layers.new()
    u_period, v_period = PERIOD_METRES[kind]
    circumference = math.pi * math.sqrt((obj.dimensions.x**2 + obj.dimensions.y**2)/2)
    turns = max(1, round(circumference / (v_period if kind == "wood" else u_period)))
    for face in mesh.polygons:
        side = abs(face.normal.z) < .99
        start = None
        for index in face.loop_indices:
            p = mesh.vertices[mesh.loops[index].vertex_index].co
            if side:
                angle = math.atan2(p.y / obj.dimensions.y, p.x / obj.dimensions.x) / math.tau
                if start is None:
                    start = angle
                angle -= round(angle - start)
                if kind == "wood":
                    u, v = p.z / u_period, -angle * turns
                else:
                    u, v = angle * turns, p.z / v_period
            else:
                u, v = p.x / u_period, p.y * face.normal.z / v_period
            layer.data[index].uv = (u + (variant * .382) % 1, v + (variant * .618) % 1)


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


def mapped_image(identifier, channel):
    # On Windows Blender may change its working directory during startup.
    # Only use the private staging directory containing the approved recipe.
    print("BOB_PBR_STAGE load_"+channel, flush=True)
    directory = Path(args[0]).resolve(strict=True).parent
    path = directory / ("pbr_"+channel+".png")
    if path.is_symlink() or path.resolve(strict=True).parent != directory:
        raise ValueError("Invalid local texture path")
    data = path.read_bytes()
    im = bpy.data.images.load(str(path), check_existing=False)
    if list(im.size) != [override["resolution"]]*2:
        raise ValueError("Invalid map resolution")
    name = identifier+"_"+channel
    im.name = name
    if channel != "basecolor":
        im.colorspace_settings.name = "Non-Color"
    print("BOB_PBR_STAGE pack_"+channel, flush=True)
    relative = "//"+name+".png"
    im.pack(data=data,data_len=len(data))
    # Clear all previously used bytes before storing shorter portable paths.
    # .blend writers can otherwise retain the end of an absolute path.
    wipe = "/" * 1023
    im.filepath_raw = wipe
    im.filepath_raw = relative
    for packed in im.packed_files:
        packed.filepath = wipe
        packed.filepath = relative
    (out / (name+".png")).write_bytes(im.packed_file.data)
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
        mapped = override is not None and m is first
        if not mapped:
            rgba, normal, orm = array("f"), array("f"), array("f")
            # Blend scene and phone maps use the same detail field. Blender stores
            # pixel rows bottom-up. Sample a complete period without a duplicated edge.
            field = SurfaceDetail(m["texture"], N + 1, 3, 1234, m["roughness"])
            heights = array("f")
            for y in range(N):
                for x in range(N):
                    z, tone, roughness = field.sample(x, N - 1 - y)
                    heights.append(z)
                    # The recipe is linear RGB. Tone is a relative sRGB multiplier.
                    factor = tone * tone
                    rgba.extend([clamp(c*factor) for c in m["color"]] + [1])
                    # ORM stores linear data. Red is neutral: no fabricated ambient occlusion.
                    orm.extend([1, clamp(roughness), m["metallic"], 1])
            for y in range(N):
                for x in range(N):
                    dx = (heights[y*N + (x+1)%N] - heights[y*N + (x-1)%N]) * 1.12
                    dy = (heights[((y+1)%N)*N + x] - heights[((y-1)%N)*N + x]) * 1.12
                    length = math.sqrt(dx*dx + dy*dy + 1)
                    normal.extend([.5-.5*dx/length, .5-.5*dy/length, .5+.5/length, 1])
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = mapped_image(m["id"], "basecolor") if mapped else image(m["id"] + "_basecolor", rgba)
        tex.location = (-750, 450)
        links.new(tex.outputs["Color"], bs.inputs["Base Color"])
        norm = nodes.new("ShaderNodeTexImage")
        norm.image = mapped_image(m["id"], "normal") if mapped else image(m["id"] + "_normal", normal, True)
        norm.location = (-750, -250)
        n = nodes.new("ShaderNodeNormalMap")
        n.location = (-370, -250)
        n.inputs["Strength"].default_value = .6
        links.new(norm.outputs["Color"], n.inputs["Color"])
        links.new(n.outputs["Normal"], bs.inputs["Normal"])
        packed = nodes.new("ShaderNodeTexImage")
        packed.image = mapped_image(m["id"], "orm") if mapped else image(m["id"] + "_orm", orm, True)
        packed.location = (-750, 100)
        separate = nodes.new("ShaderNodeSeparateColor")
        separate.mode = "RGB"
        separate.location = (-370, 100)
        links.new(packed.outputs["Color"], separate.inputs[0])
        links.new(separate.outputs[1], bs.inputs["Roughness"])
        links.new(separate.outputs[2], bs.inputs["Metallic"])
    materials[m["id"]] = mat
for variant, p in enumerate(recipe["parts"]):
    variant=p.get("uv_phase_index",variant)
    shape=p["shape"]
    if shape=="box":bpy.ops.mesh.primitive_cube_add(size=2)
    elif shape=="cylinder":bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1,depth=2)
    elif shape=="sphere":bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1)
    elif shape=="cone":bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=1,radius2=0,depth=2)
    else:bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=12,major_radius=.75,minor_radius=.25)
    obj=bpy.context.object;obj.name=p["name"];obj.dimensions=p["size"]
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if shape == "box":
        box_uv(obj, surface[p["material"]], variant, p["position"])
    elif shape == "cylinder":
        cylinder_uv(obj, surface[p["material"]], variant)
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
if override: print("BOB_PBR_STAGE export", flush=True)
bpy.ops.export_scene.gltf(filepath=str(out/"model.glb"),export_format="GLB",use_selection=True,export_apply=True)
# Scene in .blend contains model only, plus preview studio on another collection.
preview=bpy.data.collections.new("Preview Studio");scene.collection.children.link(preview)
def studio(obj):
    for col in list(obj.users_collection):col.objects.unlink(obj)
    preview.objects.link(obj)
    return obj
bpy.ops.mesh.primitive_plane_add(size=radius*18, location=(0, 0, -.00002))
floor = studio(bpy.context.object)
floor.name = "Preview floor"
mat = bpy.data.materials.new("Studio floor")
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
bs = nodes.get("Principled BSDF")
bs.inputs["Roughness"].default_value = .86
# A neutral paper sweep, darker away from the product.
position = nodes.new("ShaderNodeNewGeometry")
dot = nodes.new("ShaderNodeVectorMath")
dot.operation = "DOT_PRODUCT"
dot.inputs[1].default_value = (.58/radius, -.82/radius, 0)
links.new(position.outputs["Position"], dot.inputs[0])
amount = nodes.new("ShaderNodeMapRange")
amount.inputs["From Min"].default_value = -2.35
amount.inputs["From Max"].default_value = .65
links.new(dot.outputs["Value"], amount.inputs["Value"])
shade = nodes.new("ShaderNodeValToRGB")
shade.color_ramp.interpolation = "EASE"
shade.color_ramp.elements[0].color = (.035, .047, .07, 1)
shade.color_ramp.elements[1].color = (.19, .21, .235, 1)
links.new(amount.outputs["Result"], shade.inputs["Fac"])
links.new(shade.outputs["Color"], bs.inputs["Base Color"])
floor.data.materials.append(mat)


def point(obj, target):
    obj.rotation_euler = (target-obj.location).to_track_quat("-Z","Y").to_euler()


# Product-photography perspective with enough clearance for every bounding box corner.
direction = Vector((1.45, -2.25, 1.15)).normalized()
bpy.ops.object.camera_add(location=center + direction*radius)
cam = studio(bpy.context.object)
point(cam, center)
cam.data.type = "PERSP"
cam.data.lens = 80
cam.data.sensor_fit = "HORIZONTAL"
cam.data.sensor_width = 36
cam.data.clip_start = .001
cam.data.clip_end = max(100, 25*radius)
scene.camera = cam
orientation = cam.rotation_euler.to_matrix().transposed()
tangent = cam.data.sensor_width / (2 * cam.data.lens)
distance = 0.0
for obj in asset:
    for corner in obj.bound_box:
        p = orientation @ (obj.matrix_world @ Vector(corner) - center)
        distance = max(distance, p.z + 1.16 * max(abs(p.x), abs(p.y)*720/540) / tangent)
cam.location = center + direction*distance
bpy.context.view_layer.update()
# Broad warm key, soft fill, cool strip reflection along the outer edges.
for pos, power, width, height, color in [
        ((-2.2, -2.4, 3.2), 710, 2.9, 1.9, (1, .91, .79)),
        ((2.5, -1.7, 1.2), 90, 2.4, 2.8, (.82, .91, 1)),
        ((1.2, 2.4, 2.7), 535, 1.2, 3.5, (.76, .86, 1))]:
    bpy.ops.object.light_add(type="AREA", location=center + Vector(pos)*radius)
    light = studio(bpy.context.object)
    light.data.energy = power*radius*radius
    light.data.shape = "RECTANGLE"
    light.data.size, light.data.size_y = width*radius, height*radius
    light.data.color = color
    point(light, center)
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (.17, .205, .26, 1)
background.inputs["Strength"].default_value = .35
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.cycles.pixel_filter_type = "GAUSSIAN"
scene.cycles.filter_width = 1.75
scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=1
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
if override: print("BOB_PBR_STAGE blend", flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"model.blend"),relative_remap=False)
scene.render.filepath=str(out/"preview.png")
if override: print("BOB_PBR_STAGE render", flush=True)
bpy.ops.render.render(write_still=True)
report={"name":recipe["name"],"objects":len(asset),"triangles":tris,"materials":len(materials),"dimensions_m":[round(x,4) for x in size],"texture_files":sorted(p.name for p in out.glob("*.png") if p.name!="preview.png"),"blender_version":bpy.app.version_string}
if override:
    report["pbr"]=override
(out/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("CREATIVE_GENERATION_PASS",report,flush=True)
