import bpy,math,sys
from pathlib import Path
out=Path(sys.argv[-1]);bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
n=21;v=[(x/(n-1),y/(n-1),.012*math.sin(x*.19)*math.cos(y*.18)) for y in range(n) for x in range(n)]
f=[]
for y in range(n-1):
 for x in range(n-1):
  a=y*n+x;f.extend([(a,a+1,a+n),(a+1,a+n+1,a+n)])
mesh=bpy.data.meshes.new("relief");mesh.from_pydata(v,[],f);mesh.update();o=bpy.data.objects.new("relief",mesh);bpy.context.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
for p in mesh.polygons:p.use_smooth=True
uv=mesh.uv_layers.new(name="UVMap")
for loop in mesh.loops:
 p=mesh.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(p.x,p.y)
mat=bpy.data.materials.new("clay");mat.use_nodes=True;mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.24,.15,.07,1);mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.73;o.data.materials.append(mat)
img=bpy.data.images.new("procedural_clay",width=16,height=16,alpha=False)
img.pixels=[v for y in range(16) for x in range(16) for v in (.18+x/80,.10+y/100,.06,1)]
img.pack();tex=mat.node_tree.nodes.new("ShaderNodeTexImage");tex.image=img
mat.node_tree.links.new(tex.outputs["Color"],mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
from pathlib import Path
bpy.ops.export_scene.gltf(filepath=str(out),export_format="GLB",use_selection=True)
