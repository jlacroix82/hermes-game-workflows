extends Control
## Original geometry-only demo. The evaluator uses the exact same pure rules.
const Rules = preload("res://rules.gd")
const Store = preload("res://save_store.gd")
const RECORDS: String = "user://records.jsonl"
var mode: String = "puzzle"
var state: Dictionary = {"mode": "puzzle", "phase": "title", "feedback": "Ready"}
var records: Dictionary = {}
var status: Label
var help_text: Label
var progress_text: Label
var action_buttons: Dictionary = {}
var serial: int = 0
var input_keys: Array = []

func _ready() -> void:
	records = Rules.normalized_save(Store.load_records(RECORDS))
	var column: VBoxContainer = VBoxContainer.new()
	column.position = Vector2(24, 18)
	column.size = Vector2(912, 610)
	column.add_theme_constant_override("separation", 9)
	add_child(column)
	var heading: Label = Label.new()
	heading.text = "TRIAD LAB · three original rules experiments"
	heading.add_theme_font_size_override("font_size", 26)
	column.add_child(heading)
	var tabs: HBoxContainer = HBoxContainer.new()
	column.add_child(tabs)
	for choice in ["puzzle", "action", "management"]:
		var button: Button = Button.new()
		button.text = choice.capitalize()
		button.custom_minimum_size = Vector2(160, 44)
		button.pressed.connect(_select_mode.bind(choice))
		tabs.add_child(button)
	status = Label.new()
	status.add_theme_font_size_override("font_size", 20)
	column.add_child(status)
	help_text = Label.new()
	help_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	help_text.custom_minimum_size = Vector2(900, 76)
	help_text.add_theme_font_size_override("font_size", 18)
	column.add_child(help_text)
	var spacer: Control = Control.new()
	spacer.custom_minimum_size = Vector2(1, 210)
	column.add_child(spacer)
	var actions: HBoxContainer = HBoxContainer.new()
	column.add_child(actions)
	for item in [["Begin / Retry", "start"], ["Reset puzzle", "reset"], ["Pause action", "pause"],
		["Haul", "haul"], ["Rest", "rest"], ["End day", "end_day"], ["Title", "title"]]:
		var button: Button = Button.new()
		button.text = item[0]
		button.custom_minimum_size.y = 44
		button.pressed.connect(_button_action.bind(item[1]))
		actions.add_child(button)
		action_buttons[item[1]] = button
	progress_text = Label.new()
	progress_text.position = Vector2(630, 270)
	progress_text.size = Vector2(280, 210)
	progress_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	progress_text.add_theme_font_size_override("font_size", 20)
	add_child(progress_text)
	_refresh()

func _select_mode(choice: String) -> void:
	mode = choice
	input_keys.clear()
	state = {"mode": mode, "phase": "title", "feedback": "Ready"}
	_refresh()

func _button_action(kind: String) -> void:
	serial += 1
	_step({"type": kind, "id": "ui-" + str(serial)})

func _step(action: Dictionary) -> void:
	var before: String = JSON.stringify(records)
	Rules.apply(state, records, action)
	if state["phase"] != "playing":
		input_keys.clear()
	if JSON.stringify(records) != before:
		var error: Error = Store.append_records(RECORDS, records)
		if error != OK:
			state["feedback"] = "Records could not be saved: " + str(error)
	_refresh()

func _direction_for_key(keycode: int) -> String:
	match keycode:
		KEY_LEFT:
			return "left"
		KEY_RIGHT:
			return "right"
		KEY_UP:
			return "up"
		KEY_DOWN:
			return "down"
	return ""

func _input(event: InputEvent) -> void:
	if not (event is InputEventKey):
		return
	var key_event: InputEventKey = event as InputEventKey
	var direction: String = _direction_for_key(key_event.physical_keycode)
	if key_event.echo:
		if state["phase"] == "playing" and (
			(mode in ["puzzle", "action"] and not direction.is_empty()) or
			(mode == "action" and key_event.physical_keycode in [KEY_SPACE, KEY_P])):
			get_viewport().set_input_as_handled()
		return
	# Releases must clear local held state even if pause/focus loss changed the
	# phase between key-down and key-up. Outside play, menu navigation stays GUI-owned.
	if mode == "action" and not key_event.pressed and not direction.is_empty():
		input_keys.erase(direction)
		if state["phase"] == "playing":
			_step({"type": "input", "keys": input_keys.duplicate()})
			get_viewport().set_input_as_handled()
		return
	if state["phase"] != "playing":
		return
	# Own only active gameplay keys before focused Buttons consume GUI actions.
	# Tab/Shift-Tab and Enter remain available for normal keyboard menu operation.
	if mode == "puzzle" and not direction.is_empty():
		if key_event.pressed:
			var dx: int = int(direction == "right") - int(direction == "left")
			var dy: int = int(direction == "down") - int(direction == "up")
			_step({"type": "move", "dx": dx, "dy": dy})
		get_viewport().set_input_as_handled()
	elif mode == "action" and not direction.is_empty():
		if direction not in input_keys:
			input_keys.append(direction)
		_step({"type": "input", "keys": input_keys.duplicate()})
		get_viewport().set_input_as_handled()
	elif mode == "action" and key_event.physical_keycode == KEY_SPACE:
		if key_event.pressed:
			# Collect is a contact event; the live UI checks the center marker.
			var position_value: Array = state.get("position", [0, 0])
			if Vector2(position_value[0], position_value[1]).length() < 0.45:
				_step({"type": "collect"})
		get_viewport().set_input_as_handled()
	elif mode == "action" and key_event.physical_keycode == KEY_P:
		if key_event.pressed:
			_button_action("pause")
		get_viewport().set_input_as_handled()

func _unhandled_key_input(event: InputEvent) -> void:
	if not (event is InputEventKey):
		return
	var key_event: InputEventKey = event as InputEventKey
	if not key_event.pressed or key_event.echo:
		return
	# These are fallbacks only after focused GUI controls have had their turn.
	if key_event.physical_keycode == KEY_ENTER:
		if state["phase"] not in ["title", "won", "lost"]:
			return
		_button_action("start")
	elif key_event.physical_keycode == KEY_ESCAPE:
		_button_action("title")
	elif mode == "action" and key_event.physical_keycode == KEY_P:
		_button_action("pause")
	else:
		return
	get_viewport().set_input_as_handled()

func _process(delta: float) -> void:
	if mode == "action" and state["phase"] == "playing":
		_step({"type": "tick", "dt": delta})

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and mode == "action":
		input_keys.clear()
		Rules.apply(state, records, {"type": "focus_lost"})
		if is_instance_valid(status):
			_refresh()

func _refresh() -> void:
	var lifetime: Dictionary = records["lifetime"]
	var phase: String = str(state["phase"])
	status.text = "%s · %s · %s\nLifetime: %s runs / %s wins / %s damage" % [mode.capitalize(),
		state["phase"], state["feedback"], lifetime["runs"], lifetime["wins"], lifetime["damage_dealt"]]
	if mode == "puzzle":
		help_text.text = "Arrow keys move both pieces together. Reach the two green goals. If either piece is blocked, neither moves. Reset preserves records. Tab/Shift-Tab selects menu buttons; Enter activates them."
	elif mode == "action":
		help_text.text = "Arrow keys move the blue marker. Return to the center and press Space three times to complete. P pauses/resumes. Switching apps pauses and clears movement. Tab/Shift-Tab and Enter operate menus."
	else:
		var resources: Dictionary = state.get("resources", {"fuel": 5, "lift": 2, "credits": 0})
		help_text.text = "Haul costs 2 fuel / 1 lift and earns 3 credits. Rest restores 1 fuel / 1 lift. End day checks the 5-credit contract. Fuel %s · Lift %s · Credits %s · Day %s / 3" % [resources["fuel"], resources["lift"], resources["credits"], state.get("day", 1)]
	if phase == "title":
		progress_text.text = "Choose a mode,\nthen Begin / Retry."
	elif mode == "puzzle":
		progress_text.text = "Moves used\n%s / %s" % [state.get("moves", 0), state.get("limit", 5)]
	elif mode == "action":
		progress_text.text = "Collected\n%s / 3\n\nTime\n%.1f seconds" % [state.get("score", 0), state.get("seconds", 0.0)]
	else:
		var progress_resources: Dictionary = state.get("resources", {"fuel": 5, "lift": 2, "credits": 0})
		progress_text.text = "Contract\n%s / %s credits\n\nDay\n%s / %s" % [progress_resources["credits"], state.get("target", 5), state.get("day", 1), state.get("day_limit", 3)]
	for kind in action_buttons:
		var button: Button = action_buttons[kind] as Button
		if kind == "start":
			button.disabled = phase in ["playing", "paused"]
		elif kind == "title":
			button.disabled = phase == "title"
		elif kind == "reset":
			button.disabled = mode != "puzzle" or phase != "playing"
		elif kind == "pause":
			button.disabled = mode != "action" or phase not in ["playing", "paused"]
			button.text = "Resume action" if phase == "paused" and mode == "action" else "Pause action"
		else:
			button.disabled = mode != "management" or phase != "playing"
	queue_redraw()

func _draw() -> void:
	var origin: Vector2 = Vector2(326, 252)
	if mode == "puzzle":
		for y in range(3):
			for x in range(3):
				var color: Color = Color(0.19, 0.25, 0.33)
				if [x, y] == [1, 1]:
					color = Color(0.53, 0.23, 0.22)
				elif [x, y] in [[2, 0], [2, 2]]:
					color = Color(0.18, 0.49, 0.31)
				draw_rect(Rect2(origin + Vector2(x, y) * 68, Vector2(64, 64)), color)
		for piece in state.get("positions", [[0, 0], [0, 2]]):
			draw_circle(origin + Vector2(piece[0], piece[1]) * 68 + Vector2(32, 32), 19, Color(0.9, 0.74, 0.35))
	elif mode == "action":
		draw_rect(Rect2(origin - Vector2(90, 20), Vector2(360, 230)), Color(0.16, 0.23, 0.3))
		draw_circle(origin + Vector2(90, 95), 24, Color(0.18, 0.49, 0.31))
		var point: Array = state.get("position", [0, 0])
		draw_circle(origin + Vector2(90, 95) + Vector2(point[0], point[1]) * 45, 13, Color(0.38, 0.71, 0.95))
	else:
		var resources: Dictionary = state.get("resources", {"fuel": 5, "lift": 2, "credits": 0})
		for index in range(3):
			var amount: int = int(resources[["fuel", "lift", "credits"][index]])
			draw_rect(Rect2(origin + Vector2(-120, index * 58), Vector2(maxi(1, amount) * 30, 38)),
				Color(0.38 + index * 0.13, 0.62, 0.7 - index * 0.13))
