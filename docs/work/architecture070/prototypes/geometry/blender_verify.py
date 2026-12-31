import bpy,bmesh,json,sys,math,pathlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(sys.argv[sys.argv.index('--')+1]);limits={'open-spherical-bowl':(.48,.48,.24),'flanged-ring':(.58,.4,.14),'rounded-cap':(.36,.36,.30)}
for name,dims in limits.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(root/(name+'.glb')))
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(objects)==1
    o=objects[0]
    b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
    assert all(e.is_manifold and e.is_contiguous for e in b.edges)
    assert all(f.calc_area()>1e-10 for f in b.faces)
    assert all(abs(o.dimensions[i]-dims[i])<1e-5 for i in range(3)),tuple(o.dimensions)
    volume=b.calc_volume(signed=True);r=json.loads((root/(name+'.receipt.json')).read_text());assert abs(volume-r['reported_volume'])<=max(1e-9,volume*1e-5)
    assert o.data.materials and len(o.data.materials)==1
    material=o.data.materials[0];shader=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    m=r['material'];assert all(abs(shader.inputs['Base Color'].default_value[i]-m['baseColor'][i])<1e-5 for i in range(3))
    assert abs(shader.inputs['Metallic'].default_value-m['metallic'])<1e-5 and abs(shader.inputs['Roughness'].default_value-m['roughness'])<1e-5
    bvh=BVHTree.FromBMesh(b)
    def hit(x,y,z,dx,dy,dz):return bvh.ray_cast(Vector((x,y,z)),Vector((dx,dy,dz)))[0]
    if name=='open-spherical-bowl':
        h=hit(0,0,.1,0,0,-1);assert h is not None and abs(h.z+.20)<1e-4
        bottom=hit(0,0,-.3,0,0,1);assert bottom is not None and abs(bottom.z+.24)<1e-4
        analytic=2*math.pi/3*(.24**3-.20**3);assert abs(volume-analytic)/analytic<.04
    elif name=='flanged-ring':
        assert hit(0,0,.3,0,0,-1) is None
        h=hit(.15,0,.3,0,0,-1);assert h is not None and abs(h.z-.07)<1e-4
    else:
        h=hit(0,0,.4,0,0,-1);assert h is not None and abs(h.z-.15)<1e-4
    print('BOB_BLENDER_PASS',name,'dims',tuple(o.dimensions),'volume',volume,'faces',len(b.faces),flush=True);b.free()
