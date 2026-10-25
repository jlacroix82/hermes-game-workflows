extends SceneTree
## File-only protocol, usable with --headless. Never opens a graphical scene.
const Rules = preload("res://rules.gd")
const Store = preload("res://save_store.gd")

func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var request_path: String = ""
	var result_path: String = ""
	for index in range(args.size() - 1):
		if args[index] == "--request":
			request_path = args[index + 1]
		elif args[index] == "--result":
			result_path = args[index + 1]
	if request_path.is_empty() or result_path.is_empty() or FileAccess.file_exists(result_path):
		push_error("Provide a request and a fresh result path")
		quit(2)
		return
	var request_file: FileAccess = FileAccess.open(request_path, FileAccess.READ)
	if request_file == null:
		push_error("Cannot read request")
		quit(2)
		return
	var parsed: Variant = JSON.parse_string(request_file.get_as_text())
	request_file.close()
	if not (parsed is Dictionary) or parsed.get("kind") != "game":
		push_error("Expected a game request object")
		quit(2)
		return
	var response: Dictionary = Rules.respond(parsed)
	# Exercise the real filesystem adapter and a torn-write recovery, in the
	# evaluator's fresh owned directory, before emitting the protected result.
	var records_path: String = result_path + ".records.jsonl"
	if FileAccess.file_exists(records_path) or Store.append_records(records_path, response["save"]) != OK:
		push_error("Fresh synthetic save journal could not be written")
		quit(2)
		return
	var torn: FileAccess = FileAccess.open(records_path, FileAccess.READ_WRITE)
	torn.seek_end()
	torn.store_string("{torn synthetic final line")
	torn.close()
	response["save"] = Store.load_records(records_path)
	var output: FileAccess = FileAccess.open(result_path, FileAccess.WRITE)
	if output == null:
		push_error("Cannot create result")
		quit(2)
		return
	output.store_string(JSON.stringify(response))
	output.close()
	quit(0)
