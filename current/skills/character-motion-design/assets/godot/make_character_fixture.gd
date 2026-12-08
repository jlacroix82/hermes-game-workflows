extends SceneTree
## Generates original synthetic inventory data in an isolated authorized project.
## No supplied/commercial character, retargeting or animation-quality claim.
## Defaults: res://synthetic_character.tscn; optional --glb for GLB roundtrip.
## Optional --output=res://fixture.tscn and --glb=res://fixture.glb.
## API sources: Godot 4 Skeleton3D, Skin, PrimitiveMesh, Animation,
## PackedScene and GLTFDocument class references. Root owns guarded execution.

var output_path: String = "res://synthetic_character.tscn"
var glb_path: String = ""
var failed: bool = false
var finished: bool = false
var character: Node3D
var checks: Array[Dictionary] = []
var outputs: Dictionary = {}


func _initialize() -> void:
	call_deferred("_run")


func _check(name: String, passed: bool, expected: Variant, observed: Variant) -> void:
	checks.append({"name": name, "passed": passed, "expected": expected, "observed": observed})
	failed = failed or not passed


func _safe_resource_path(path: String, suffix: String) -> bool:
	if not path.begins_with("res://") or not path.ends_with(suffix):
		return false
	var relative: String = path.trim_prefix("res://")
	if relative.contains("\\") or relative.contains(":"):
		return false
	for component in relative.split("/"):
		if component in ["", ".", ".."]:
			return false
	return true


func _position_track(animation: Animation, bone_name: String, times: Array[float], values: Array[Vector3]) -> void:
	var track: int = animation.add_track(Animation.TYPE_POSITION_3D)
	animation.track_set_path(track, NodePath("Skeleton3D:" + bone_name))
	for index in range(times.size()):
		animation.position_track_insert_key(track, times[index], values[index])


func _build_character() -> Node3D:
	var node: Node3D = Node3D.new()
	node.name = "SyntheticCharacter"
	node.set_meta("provenance", "Generated original primitive fixture; no production model or motion quality claim")
	var skeleton: Skeleton3D = Skeleton3D.new()
	skeleton.name = "Skeleton3D"
	node.add_child(skeleton)
	skeleton.owner = node
	var names: Array[String] = ["Root", "Hips", "LeftFoot", "RightFoot"]
	var parents: Array[int] = [-1, 0, 1, 1]
	var origins: Array[Vector3] = [Vector3.ZERO, Vector3(0.0, 0.9, 0.0),
		Vector3(-0.2, -0.9, 0.0), Vector3(0.2, -0.9, 0.0)]
	var global_rests: Array[Transform3D] = []
	var skin: Skin = Skin.new()
	for index in range(names.size()):
		skeleton.add_bone(names[index])
		skeleton.set_bone_parent(index, parents[index])
		var rest: Transform3D = Transform3D(Basis.IDENTITY, origins[index])
		skeleton.set_bone_rest(index, rest)
		var global_rest: Transform3D = rest if parents[index] < 0 else global_rests[parents[index]] * rest
		global_rests.append(global_rest)
		skin.add_named_bind(names[index], global_rest.affine_inverse())
	skeleton.reset_bone_poses()
	# A rigid box weighted entirely to Hips exercises skin inventory, not
	# anatomical deformation. Vertex coordinates and skeleton share one space.
	var primitive: BoxMesh = BoxMesh.new()
	primitive.size = Vector3(0.6, 1.6, 0.4)
	var arrays: Array = primitive.get_mesh_arrays()
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var bones: PackedInt32Array = PackedInt32Array()
	var weights: PackedFloat32Array = PackedFloat32Array()
	bones.resize(vertices.size() * 4)
	weights.resize(vertices.size() * 4)
	for index in range(vertices.size()):
		vertices[index] += Vector3(0.0, 0.9, 0.0)
		bones[index * 4] = 1
		weights[index * 4] = 1.0
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_BONES] = bones
	arrays[Mesh.ARRAY_WEIGHTS] = weights
	var mesh: ArrayMesh = ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mesh_instance: MeshInstance3D = MeshInstance3D.new()
	mesh_instance.name = "RigidBoxProxy"
	mesh_instance.mesh = mesh
	mesh_instance.skin = skin
	mesh_instance.skeleton = NodePath("../Skeleton3D")
	node.add_child(mesh_instance)
	mesh_instance.owner = node
	var player: AnimationPlayer = AnimationPlayer.new()
	player.name = "AnimationPlayer"
	player.root_node = NodePath("..")
	player.root_motion_track = NodePath("Skeleton3D:Root")
	node.add_child(player)
	player.owner = node
	var library: AnimationLibrary = AnimationLibrary.new()
	var walk: Animation = Animation.new()
	walk.length = 1.0
	walk.loop_mode = Animation.LOOP_LINEAR
	_position_track(walk, "Root", [0.0, 1.0], [Vector3.ZERO, Vector3(0.0, 0.0, 1.0)])
	_position_track(walk, "Hips", [0.0, 0.25, 0.5, 0.75, 1.0],
		[Vector3(0.0, 0.9, 0.0), Vector3(0.0, 0.95, 0.0), Vector3(0.0, 0.9, 0.0),
		Vector3(0.0, 0.95, 0.0), Vector3(0.0, 0.9, 0.0)])
	library.add_animation("walk", walk)
	var jump: Animation = Animation.new()
	jump.length = 0.6
	jump.loop_mode = Animation.LOOP_NONE
	_position_track(jump, "Root", [0.0, 0.3, 0.6],
		[Vector3.ZERO, Vector3(0.0, 0.5, 0.0), Vector3.ZERO])
	_position_track(jump, "Hips", [0.0, 0.6], [Vector3(0.0, 0.9, 0.0), Vector3(0.0, 0.9, 0.0)])
	library.add_animation("jump", jump)
	player.add_animation_library("", library)
	return node


func _inventory(node: Node) -> Dictionary:
	var pending: Array[Node] = [node]
	var bone_count: int = 0
	var mesh_count: int = 0
	var clips: Array[Dictionary] = []
	while not pending.is_empty():
		var current: Node = pending.pop_back()
		if current is Skeleton3D:
			bone_count += (current as Skeleton3D).get_bone_count()
		if current is MeshInstance3D:
			mesh_count += 1
		if current is AnimationMixer:
			var mixer: AnimationMixer = current as AnimationMixer
			for clip_name in mixer.get_animation_list():
				var animation: Animation = mixer.get_animation(clip_name)
				clips.append({"name": str(clip_name), "length_seconds": animation.length,
					"loop_mode": int(animation.loop_mode), "track_count": animation.get_track_count()})
		for child in current.get_children():
			pending.append(child)
	return {"bones": bone_count, "meshes": mesh_count, "clips": clips}


func _finish(reason: String = "completed") -> void:
	if finished:
		return
	finished = true
	if is_instance_valid(character):
		if character.is_inside_tree():
			root.remove_child(character)
		character.free()
	var inventory: Dictionary = outputs.get("source_inventory", {})
	print("RESULT_JSON ", JSON.stringify({"schema_version": 1,
		"fixture": "generated_character_inventory_proxy", "ok": not failed,
		"scene": output_path, "counts": {"bones": inventory.get("bones", 0),
			"clips": inventory.get("clips", []).size(), "meshes": inventory.get("meshes", 0)},
		"reason": reason, "synthetic_only": true, "outputs": outputs, "checks": checks,
		"limitations": "Original four-bone rigid primitive and arbitrary test clips; no modeling, locomotion, retargeting or visual-quality acceptance. GLB loop metadata is reported, not guaranteed."}))
	quit(1 if failed else 0)


func _run() -> void:
	if root.get_child_count() != 0:
		_check("isolated_project", false, "no autoload/main-scene children", root.get_child_count())
		_finish("isolated_project_required")
		return
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--output="):
			output_path = argument.trim_prefix("--output=")
		elif argument == "--glb":
			glb_path = "res://synthetic_character.glb"
		elif argument.begins_with("--glb="):
			glb_path = argument.trim_prefix("--glb=")
		else:
			_check("arguments", false, "known fixture arguments", argument)
	_check("output_path", _safe_resource_path(output_path, ".tscn"), "project-local .tscn", output_path)
	if glb_path != "":
		_check("glb_path", _safe_resource_path(glb_path, ".glb"), "project-local .glb", glb_path)
	if failed:
		_finish("invalid_arguments")
		return
	character = _build_character()
	var source_inventory: Dictionary = _inventory(character)
	outputs["source_inventory"] = source_inventory
	_check("source_inventory", source_inventory["bones"] == 4 and source_inventory["meshes"] == 1
		and source_inventory["clips"].size() == 2,
		{"bones": 4, "meshes": 1, "clips": 2}, source_inventory)
	var packed: PackedScene = PackedScene.new()
	var pack_error: Error = packed.pack(character)
	_check("pack_owned_nodes", pack_error == OK, OK, pack_error)
	if pack_error != OK:
		_finish("pack_failed")
		return
	var save_error: Error = ResourceSaver.save(packed, output_path)
	_check("save_tscn", save_error == OK, OK, save_error)
	outputs["tscn"] = output_path
	if save_error != OK:
		_finish("save_failed")
		return
	var saved: PackedScene = ResourceLoader.load(output_path, "PackedScene", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	var reloaded: Node = saved.instantiate() if saved != null else null
	var saved_inventory: Dictionary = _inventory(reloaded) if reloaded != null else {}
	_check("saved_scene_readback", saved_inventory == source_inventory, source_inventory, saved_inventory)
	if reloaded != null:
		reloaded.free()
	if glb_path != "":
		root.add_child(character)
		await process_frame
		var document: GLTFDocument = GLTFDocument.new()
		var export_state: GLTFState = GLTFState.new()
		var append_error: Error = document.append_from_scene(character, export_state)
		_check("glb_export_scene", append_error == OK, OK, append_error)
		if append_error == OK:
			var write_error: Error = document.write_to_filesystem(export_state, ProjectSettings.globalize_path(glb_path))
			_check("glb_write", write_error == OK, OK, write_error)
			if write_error == OK:
				outputs["glb"] = glb_path
				var import_state: GLTFState = GLTFState.new()
				var import_error: Error = document.append_from_file(ProjectSettings.globalize_path(glb_path), import_state)
				_check("glb_parse", import_error == OK, OK, import_error)
				if import_error == OK:
					var roundtrip: Node = document.generate_scene(import_state, 30.0)
					var roundtrip_inventory: Dictionary = _inventory(roundtrip) if roundtrip != null else {}
					outputs["glb_roundtrip_inventory"] = roundtrip_inventory
					_check("glb_roundtrip_counts", roundtrip_inventory.get("bones", 0) == 4
						and roundtrip_inventory.get("meshes", 0) == 1
						and roundtrip_inventory.get("clips", []).size() == 2,
						{"bones": 4, "meshes": 1, "clips": 2}, roundtrip_inventory)
					if roundtrip != null:
						roundtrip.free()
	_finish()
