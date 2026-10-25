extends RefCounted
## Minimal append-only demonstration: a torn final line cannot destroy old facts.
## A production game also needs size budgets, compaction, backup and sync policy.

static func load_records(path: String) -> Dictionary:
	var latest: Dictionary = {}
	if not FileAccess.file_exists(path):
		return latest
	var stream: FileAccess = FileAccess.open(path, FileAccess.READ)
	if stream == null:
		return latest
	while not stream.eof_reached():
		var line: String = stream.get_line()
		var parser: JSON = JSON.new()
		if parser.parse(line) == OK and parser.data is Dictionary:
			var record: Dictionary = parser.data
			if record.has("lifetime") and record["lifetime"] is Dictionary:
				latest = record.duplicate(true)
	stream.close()
	return latest

static func append_records(path: String, records: Dictionary) -> Error:
	var stream: FileAccess
	if FileAccess.file_exists(path):
		stream = FileAccess.open(path, FileAccess.READ_WRITE)
	else:
		stream = FileAccess.open(path, FileAccess.WRITE_READ)
	if stream == null:
		return FileAccess.get_open_error()
	var length: int = stream.get_length()
	if length > 0:
		stream.seek(length - 1)
		if stream.get_8() != 10:
			stream.seek_end()
			stream.store_string("\n")
	stream.seek_end()
	stream.store_string(JSON.stringify(records) + "\n")
	stream.flush()
	var status: Error = stream.get_error()
	stream.close()
	return status
