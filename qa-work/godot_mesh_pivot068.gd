extends SceneTree
var failed := false
func need(value: bool, message: String) -> void:
 if not value:
  failed = true
  push_error(message)
func load_glb(path: String) -> Node3D:
 var doc := GLTFDocument.new()
 var state := GLTFState.new()
 var code := doc.append_from_file(path, state)
 need(code == OK, "GLTF import error " + str(code))
 if code != OK:
  return null
 var root := doc.generate_scene(state)
 need(root is Node3D, "scene root missing")
 if root == null:
  return null
 get_root().add_child(root)
 return root
func mesh_named(root: Node3D, name: String) -> MeshInstance3D:
 var o := root.find_child(name, true, false)
 need(o is MeshInstance3D, "missing mesh " + name)
 return o as MeshInstance3D
func vertices(o: MeshInstance3D) -> Array[Vector3]:
 var points: Array[Vector3] = []
 for i in o.mesh.get_surface_count():
  var data := o.mesh.surface_get_arrays(i)
  for p: Vector3 in data[Mesh.ARRAY_VERTEX]:
   points.append(o.global_transform * p)
 return points
func nearest_error(a: Array[Vector3], b: Array[Vector3]) -> float:
 var worst := 0.0
 for p in a:
  var best := INF
  for q in b:
   best = minf(best, p.distance_to(q))
  worst = maxf(worst, best)
 return worst
func run_test() -> void:
 var args := OS.get_cmdline_user_args()
 var dir := args[0]
 var original := load_glb(dir.path_join("original.glb"))
 var src_hinge := mesh_named(original, "klapa")
 var src_other := mesh_named(original, "kopia")
 var hpoints := vertices(src_hinge)
 var opoints := vertices(src_other)
 for case_name in ["left","bottom"]:
  var model := load_glb(dir.path_join(case_name + ".glb"))
  var a := mesh_named(model, "klapa")
  var b := mesh_named(model, "kopia")
  var aa := vertices(a)
  var bb := vertices(b)
  var err := maxf(maxf(nearest_error(hpoints,aa),nearest_error(aa,hpoints)),maxf(nearest_error(opoints,bb),nearest_error(bb,opoints)))
  need(err <= 0.00002, "actual Godot geometry moved")
  var selected := a if case_name == "left" else b
  var other := b if case_name == "left" else a
  var old_other := other.global_position
  var box := selected.mesh.get_aabb()
  var pivot := selected.global_position
  var report: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(case_name + ".json")))
  var r: Array = report["new_pivot_world_m"]
  need(pivot.distance_to(Vector3(r[0],r[1],r[2]))<=.00002,"actual Godot pivot differs")
  var movement := 0.0
  if case_name == "left":
   need(absf(box.position.x)<.00001,"left pivot not at local edge")
   var hinge := selected.global_transform * Vector3(0,box.end.y,0)
   var free := selected.global_transform * Vector3(box.end.x,0,0)
   selected.rotate_y(PI/2)
   var hinge_end := selected.global_transform * Vector3(0,box.end.y,0)
   var free_end := selected.global_transform * Vector3(box.end.x,0,0)
   movement = free.distance_to(free_end)
   need(hinge.distance_to(hinge_end)<.00002,"hinge moved during Godot rotation")
   need(movement>.5,"free end did not rotate")
   need(other.global_position.distance_to(old_other)<.00001,"other shared node moved")
  else:
   need(absf(box.position.y)<.00001,"bottom pivot not at local base")
  need(selected.mesh.surface_get_material(0) is StandardMaterial3D,"material missing")
  var material := selected.mesh.surface_get_material(0) as StandardMaterial3D
  need(material.albedo_texture!=null,"embedded texture missing in Godot")
  print("GODOT_PIVOT ",case_name," world error ",err," pivot ",pivot," hinge free end move ",movement," texture ",material.albedo_texture.get_size())
  model.queue_free()
 original.queue_free()
 quit(1 if failed else 0)
func _initialize() -> void:
 call_deferred("run_test")
