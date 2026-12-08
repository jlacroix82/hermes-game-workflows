# Adapted from EL4CTEO/godot-skills, MIT (UPSTREAM-LICENSE.txt).
# Loading scripts and autoloads can execute _init(). Use trusted isolated projects.
extends SceneTree


func _initialize() -> void:
	for autoload in root.get_children():
		root.remove_child(autoload)
		autoload.free()
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("Expected a compile-check input manifest")
		quit(2)
		return
	var manifest: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	if not manifest is Dictionary or not manifest.get("paths") is Array or not manifest.get("run_id") is String:
		push_error("Invalid compile-check input manifest")
		quit(2)
		return
	var run_id: String = manifest["run_id"]
	var checked := 0
	var failed := false
	for raw_path: Variant in manifest["paths"]:
		if not raw_path is String:
			push_error("Invalid compile-check path")
			quit(2)
			return
		var path: String = raw_path
		print("@@CHECK ", JSON.stringify({"run_id": run_id, "event": "start", "path": path}))
		var script := ResourceLoader.load(path, "GDScript", ResourceLoader.CACHE_MODE_IGNORE) as GDScript
		var loaded := script != null and script.reload() == OK
		failed = failed or not loaded
		checked += 1
		print("@@CHECK ", JSON.stringify({"run_id": run_id, "event": "done", "path": path, "ok": loaded}))
	print("@@COMPLETE ", JSON.stringify({"run_id": run_id, "checked": checked}))
	quit(1 if failed else 0)
