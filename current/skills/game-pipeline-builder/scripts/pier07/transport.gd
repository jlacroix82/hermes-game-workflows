extends Node

var _busy: bool = false
var _last_mail_dir: String = ""


func _ready():
	var mail_dir := OS.get_environment("PIER_MAIL")
	if mail_dir.is_empty():
		set_physics_process(false)
		return
	if not mail_dir.is_relative_path() and not DirAccess.dir_exists_absolute(mail_dir):
		DirAccess.make_dir_recursive_absolute(mail_dir)
	call_deferred("_post_ready", mail_dir)


func _physics_process(_delta):
	if _busy:
		return

	var request_path := _mail_path("request.json")
	if not FileAccess.file_exists(request_path):
		return

	var req_file := FileAccess.open(request_path, FileAccess.READ)
	if req_file == null:
		push_error("Transport cannot open %s" % request_path)
		return

	_busy = true
	var raw := req_file.get_as_text()
	req_file.close()
	var parsed_variant: Variant = JSON.parse_string(raw)
	var should_quit := false
	var should_reload := false
	var reply_id: int = -1
	var direction := Vector2.ZERO
	var step_count := 0
	var reset_requested := false
	var capture_requested := false
	var parent_node: Node = get_parent()

	if parsed_variant is Dictionary:
		var request: Dictionary = parsed_variant
		reply_id = int(request.get("id", -1))
		should_quit = _as_bool(request.get("stop", false))
		should_reload = _as_bool(request.get("reload", false))
		reset_requested = _as_bool(request.get("reset", false))
		capture_requested = _as_bool(request.get("capture", false))
		var x_value: float = clampf(float(request.get("x", 0)), -1.0, 1.0)
		var z_value: float = clampf(float(request.get("z", 0)), -1.0, 1.0)
		step_count = clampi(int(request.get("steps", 0)), 0, 12)
		direction = Vector2(x_value, z_value)
	else:
		push_error("Transport cannot parse %s" % request_path)

	var mail_dir := OS.get_environment("PIER_MAIL")
	if not mail_dir.is_empty():
		DirAccess.remove_absolute(_mail_path("request.json"))

	if should_reload:
		get_tree().call_deferred("reload_current_scene")
		return
	if should_quit:
		get_tree().quit()
		return

	if reset_requested and parent_node.has_method("reset_run"):
		parent_node.call("reset_run")
	for i in step_count:
		if parent_node.has_method("advance"):
			parent_node.call("advance", direction)
	if capture_requested:
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		image.save_jpg(_mail_path("frame.jpg"), 0.88)
	_write_reply(reply_id)
	_busy = false


func _write_reply(id: int):
	var player_node := get_parent().get_node_or_null("Player") as CharacterBody3D
	var position_vector := Vector3.ZERO
	if player_node != null:
		position_vector = player_node.position

	var animations: Array[String] = []
	_collect_animations(get_parent(), animations)

	var bones := 0
	bones = _collect_bones(get_parent())

	var response := {
		"id": id,
		"x": position_vector.x,
		"z": position_vector.z,
		"won": get_parent().get("won"),
		"hits": get_parent().get("hits"),
		"pid": OS.get_process_id(),
		"animations": animations,
		"bones": bones,
	}

	var json_string := JSON.stringify(response)
	var tmp_path := _mail_path("reply.tmp")
	var final_path := _mail_path("reply.json")
	var output := FileAccess.open(tmp_path, FileAccess.WRITE)
	if output == null:
		push_error("Transport cannot write %s" % tmp_path)
		return
	output.store_string(json_string)
	output.flush()
	output.close()
	var rename_err := DirAccess.rename_absolute(tmp_path, final_path)
	if rename_err != OK:
		push_error("Transport cannot rename %s to %s (%d)" % [tmp_path, final_path, rename_err])


func _collect_animations(node: Node, names: Array[String]):
	for child in node.get_children():
		if child is AnimationPlayer:
			for animation_name in (child as AnimationPlayer).get_animation_list():
				names.append(animation_name)
		_collect_animations(child, names)


func _collect_bones(parent: Node) -> int:
	var max_count := 0
	for child in parent.get_children():
		var count := 0
		if child is Skeleton3D:
			count = child.get_bone_count()
		count = maxi(count, _collect_bones(child))
		max_count = maxi(max_count, count)
	return max_count

func _post_ready(mail_dir: String):
	if mail_dir.is_empty():
		push_warning("Transport: PIER_MAIL is unset; ready marker will be written inside project.")
		mail_dir = "."
	var ready_file := FileAccess.open(mail_dir.path_join("ready"), FileAccess.WRITE)
	if ready_file == null:
		push_error("Transport cannot create ready file in %s" % mail_dir)
		return
	ready_file.close()


func _mail_path(filename: String) -> String:
	var mail_dir := OS.get_environment("PIER_MAIL")
	if mail_dir.is_empty():
		mail_dir = "."
	return mail_dir.path_join(filename)


func _as_bool(value: Variant) -> bool:
	if value is bool:
		return value
	if value is float or value is int:
		return value != 0
	return false
