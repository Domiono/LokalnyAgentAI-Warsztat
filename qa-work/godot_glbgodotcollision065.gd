extends SceneTree
func _initialize():
    call_deferred("run")
func run():
    var scene = load("res://collision.tscn")
    if scene == null:
        fail("scene load"); return
    var body = scene.instantiate()
    root.add_child(body)
    var gd = GLTFDocument.new()
    var state = GLTFState.new()
    if gd.append_from_file("res://prop.glb",state) != OK:
        fail("source GLB import");return
    var model = gd.generate_scene(state)
    root.add_child(model)
    if not body is StaticBody3D or not body.get_node("CollisionShape3D").shape is ConcavePolygonShape3D:
        fail("wrong shape");return
    var candidates = model.find_children("*","MeshInstance3D",true,false)
    if candidates.size()!=1:fail("source mesh count");return
    var mi = candidates[0]
    var original = mi.mesh.get_faces()
    if original.size()!=12:fail("source face count");return
    var faces=body.get_node("CollisionShape3D").shape.get_faces()
    if faces.size()!=12:fail("triangle count");return
    for p in faces:
        if abs(p.x-2.0)>0.00001:fail("world transform");return
    for p in original:
        var world = mi.global_transform * p
        var found = false
        for f in faces:
            if world.distance_to(f)<0.00001:found=true;break
        if not found:fail("source render mesh does not match collision");return
    await physics_frame
    await physics_frame
    var space = root.world_3d.direct_space_state
    for z in [-2.8,0.8]:
        for direction in [-1,1]:
            var a=Vector3(2+direction,2,z)
            var b=Vector3(2-direction,2,z)
            var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b))
            if hit.is_empty() or abs(hit.position.x-2.0)>0.0001:
                fail("panel ray missed "+str(z));return
    if not space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(1,2,-1),Vector3(3,2,-1))).is_empty():
        fail("opening blocked");return
    print("GODOT_COLLISION_PASS faces=",faces.size()," 4 panel ray hits from both sides, center doorway ray passed")
    quit(0)
func fail(msg):
    push_error(msg)
    quit(1)
