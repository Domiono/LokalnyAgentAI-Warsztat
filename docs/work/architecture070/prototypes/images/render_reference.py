"""Synthetic reference render, NOT diffusion or evidence of photorealism."""
import bpy,sys,math,pathlib
from mathutils import Vector
out=pathlib.Path(sys.argv[sys.argv.index('--')+1]);mesh=pathlib.Path(sys.argv[sys.argv.index('--')+2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(mesh));o=next(o for o in bpy.context.scene.objects if o.type=='MESH');o.location.z+=.24
bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,-.015));floor=bpy.context.object
m=bpy.data.materials.new('Studio');m.diffuse_color=(.4,.43,.45,1);floor.data.materials.append(m)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(1.1,-1.05,.82));camera=bpy.context.object;aim(camera,(0,0,.12));camera.data.lens=55;bpy.context.scene.camera=camera
for loc,power,size in [((.6,-.5,1.3),120,.7),((-.5,.2,1.1),80,1)]:
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;aim(l,(0,0,.05))
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=512;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
