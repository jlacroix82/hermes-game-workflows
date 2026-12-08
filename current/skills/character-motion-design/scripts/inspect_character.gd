# Bounded, non-playing resource inventory. Loading/instantiation is trusted execution.
# Godot 4 APIs: Skeleton3D, AnimationMixer, Animation, Mesh, MeshInstance3D and Skin.
# This script neither imports nor saves the project and never adds the inspected scene
# to the tree. _init(), resource code and autoload initialization can still run.
extends SceneTree

const LIMITS := {"nodes": 2048, "skeletons": 64, "bones": 512, "mixers": 64,
	"clips": 200, "meshes": 128, "diagnostics": 100}
var report: Dictionary = {
	"schema_version": 1, "ok": false, "inventory_complete": true, "limits": LIMITS,
	"counts": {"nodes": 0, "bones": 0, "clips": 0}, "skeletons": [],
	"animation_mixers": [], "meshes": [], "diagnostics": [], "diagnostic_count": 0}
var failed := false
var scene_root: Node


func _problem(severity: String, code: String, path: String, message: String) -> void:
	if severity == "error":
		failed = true
	report["diagnostic_count"] += 1
	if report["diagnostics"].size() < LIMITS["diagnostics"]:
		report["diagnostics"].append({"severity": severity, "code": code,
			"path": path.left(1024), "message": message.left(512)})
	else:
		report["inventory_complete"] = false
		failed = true


func _limit(kind: String, path: String) -> void:
	report["inventory_complete"] = false
	_problem("error", "inventory_limit", path, "Report limit reached: " + kind)


func _text(value: String) -> String:
	if value.length() > 1024:
		_limit("string length", "")
	return value.left(1024)


func _number(value: float, path: String) -> Variant:
	if not is_finite(value):
		_problem("error", "nonfinite_number", path, "Nonfinite numeric data")
		return null
	return value


func _vector(value: Vector3, path: String) -> Array:
	return [_number(value.x, path), _number(value.y, path), _number(value.z, path)]


func _basis_columns(value: Basis, path: String) -> Array:
	# Basis.x/y/z are columns, preserving rotation, scale and shear for review.
	return [_vector(value.x, path), _vector(value.y, path), _vector(value.z, path)]


func _skeleton(node: Skeleton3D, path: String) -> void:
	if report["skeletons"].size() >= LIMITS["skeletons"]:
		_limit("skeletons", path)
		return
	var count := node.get_bone_count()
	var available: int = maxi(0, LIMITS["bones"] - int(report["counts"]["bones"]))
	var local_transform := node.transform
	var entry := {"path": path, "bone_count": count, "bones": [],
		"skeleton_local_transform": {"origin": _vector(local_transform.origin, path),
			"basis_columns": _basis_columns(local_transform.basis, path)}}
	var names := {}
	for index in range(mini(count, available)):
		var bone_name := node.get_bone_name(index)
		var parent := node.get_bone_parent(index)
		var rest := node.get_bone_rest(index)
		var determinant := rest.basis.determinant()
		entry["bones"].append({"index": index, "name": _text(bone_name), "parent": parent,
			"rest_basis_determinant": _number(determinant, path), "rest_origin": _vector(rest.origin, path),
			"rest_basis_columns": _basis_columns(rest.basis, path)})
		report["counts"]["bones"] += 1
		if bone_name == "" or names.has(bone_name):
			_problem("error", "bone_name", path, "Empty or duplicate bone name at index %s" % index)
		names[bone_name] = true
		if parent < -1 or parent >= count or parent == index:
			_problem("error", "bone_parent", path, "Invalid parent at bone index %s" % index)
		if is_finite(determinant) and absf(determinant) < 0.00000001:
			_problem("error", "singular_bone_rest", path, "Near-zero rest-basis determinant at bone index %s" % index)
		elif is_finite(determinant) and determinant < 0.0:
			_problem("warning", "reflected_bone_rest", path, "Negative rest-basis determinant; review intended orientation at bone %s" % index)
	if count > available:
		_limit("bones", path)
	report["skeletons"].append(entry)


func _mixer(node: AnimationMixer, path: String) -> void:
	if report["animation_mixers"].size() >= LIMITS["mixers"]:
		_limit("animation mixers", path)
		return
	var names := node.get_animation_list()
	var available: int = maxi(0, LIMITS["clips"] - int(report["counts"]["clips"]))
	var entry := {"path": path, "class": node.get_class(), "clip_count": names.size(), "clips": [],
		"root_motion_track": _text(str(node.root_motion_track)), "root_node": _text(str(node.root_node))}
	for index in range(mini(names.size(), available)):
		var animation := node.get_animation(names[index])
		if animation == null:
			_problem("error", "missing_animation", path, "Listed animation could not be retrieved")
			report["inventory_complete"] = false
			continue
		entry["clips"].append({"name": _text(names[index]),
			"length_seconds": _number(animation.length, path), "loop_mode": int(animation.loop_mode),
			"track_count": animation.get_track_count()})
		report["counts"]["clips"] += 1
		if animation.length < 0.0 or int(animation.loop_mode) not in [0, 1, 2]:
			_problem("error", "animation_data", path, "Invalid clip duration or loop mode")
	if names.size() > available:
		_limit("animation clips", path)
	report["animation_mixers"].append(entry)


func _mesh(node: MeshInstance3D, path: String) -> void:
	if report["meshes"].size() >= LIMITS["meshes"]:
		_limit("meshes", path)
		return
	var skeleton_path := node.skeleton
	var skeleton: Node = node.get_node_or_null(skeleton_path) if not skeleton_path.is_empty() else null
	var bindings := node.skin.get_bind_count() if node.skin != null else 0
	var entry := {"path": path, "mesh_present": node.mesh != null, "surface_count": 0,
		"local_bounds": null, "skin_bind_count": bindings, "skin_present": node.skin != null,
		"skeleton_path": _text(str(skeleton_path)), "skeleton_resolved": skeleton is Skeleton3D}
	if node.mesh == null:
		_problem("warning", "empty_mesh_instance", path, "MeshInstance3D has no mesh resource")
	else:
		entry["mesh_resource_path"] = _text(node.mesh.resource_path)
		entry["surface_count"] = node.mesh.get_surface_count()
		if node.mesh is ArrayMesh or node.mesh is PrimitiveMesh:
			var bounds := node.mesh.get_aabb()
			entry["local_bounds"] = {"position": _vector(bounds.position, path), "size": _vector(bounds.size, path)}
			if bounds.size.x < 0.0 or bounds.size.y < 0.0 or bounds.size.z < 0.0:
				_problem("error", "invalid_mesh_bounds", path, "Mesh-local AABB has negative size")
		else:
			_problem("warning", "uninspected_mesh_bounds", path, "Mesh-local AABB inspection covers ArrayMesh and PrimitiveMesh only")
	if bindings > 0 and skeleton_path.is_empty():
		_problem("warning", "implicit_skeleton", path, "Skin has binds but no explicit skeleton path; effective compatibility behavior is not inspected")
	elif bindings > 0 and not skeleton is Skeleton3D:
		_problem("error", "missing_skeleton", path, "Explicit skin skeleton path does not resolve to Skeleton3D")
	report["meshes"].append(entry)


func _inventory() -> void:
	var pending: Array[Node] = [scene_root]
	while not pending.is_empty():
		var node: Node = pending.pop_back()
		report["counts"]["nodes"] += 1
		var path := _text(str(scene_root.get_path_to(node)))
		if node is Skeleton3D:
			_skeleton(node, path)
		if node is AnimationMixer:
			_mixer(node, path)
		if node is MeshInstance3D:
			_mesh(node, path)
		for child in node.get_children():
			if int(report["counts"]["nodes"]) + pending.size() >= LIMITS["nodes"]:
				_limit("scene nodes", path)
				break
			pending.append(child)


func _initialize() -> void:
	# Autoload _init() may already have run; prevent intentional tree entry/_ready().
	for autoload in root.get_children():
		root.remove_child(autoload)
		autoload.free()
	var args := OS.get_cmdline_user_args()
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[0])) if args.size() == 1 else null
	var spec: Dictionary = parsed if parsed is Dictionary else {}
	report["run_id"] = str(spec.get("run_id", ""))
	report["scene"] = str(spec.get("scene", ""))
	if report["run_id"] == "" or not str(report["scene"]).begins_with("res://"):
		report["inventory_complete"] = false
		_problem("error", "request", "", "Missing or invalid wrapper-owned request")
	else:
		var packed := ResourceLoader.load(report["scene"]) as PackedScene
		if packed == null or not packed.can_instantiate():
			report["inventory_complete"] = false
			_problem("error", "scene_load", report["scene"], "Scene did not load as an instantiable PackedScene; no automatic import attempted")
		else:
			scene_root = packed.instantiate()
			if scene_root == null:
				report["inventory_complete"] = false
				_problem("error", "scene_instance", report["scene"], "Scene instantiation failed")
			else:
				_inventory()
	if is_instance_valid(scene_root):
		scene_root.free()
	report["ok"] = not failed and report["inventory_complete"]
	print("@@CHARACTER_INSPECT ", JSON.stringify(report))
	quit(0 if report["ok"] else 1)
