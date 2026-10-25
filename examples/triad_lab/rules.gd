extends RefCounted
## Pure original rules. Requests and results are JSON-compatible dictionaries.
## No filesystem, clock, random generator, network or engine-global mutations.

static func normalized_save(value: Dictionary) -> Dictionary:
	var result: Dictionary = value.duplicate(true)
	if not result.has("schema_version"):
		result["schema_version"] = 1
	if not result.has("lifetime"):
		result["lifetime"] = {}
	var lifetime: Dictionary = result["lifetime"]
	for field in ["runs", "wins", "damage_dealt"]:
		if not lifetime.has(field):
			lifetime[field] = 0
	return result

static func begin(state: Dictionary, save: Dictionary, mode: String) -> void:
	state.merge({"phase": "playing", "feedback": "Started"}, true)
	save["lifetime"]["runs"] = int(save["lifetime"]["runs"]) + 1
	if mode == "puzzle":
		state.merge({"positions": [[0, 0], [0, 2]], "moves": 0, "limit": 5}, true)
	elif mode == "action":
		state.merge({"position": [0.0, 0.0], "held": [], "seconds": 0.0,
			"health": 10, "score": 0}, true)
	elif mode == "management":
		state.merge({"resources": {"fuel": 5, "lift": 2, "credits": 0}, "day": 1,
			"day_limit": 3, "target": 5, "processed": []}, true)

static func win(state: Dictionary, save: Dictionary) -> void:
	if state["phase"] == "playing":
		state.merge({"phase": "won", "feedback": "Complete"}, true)
		save["lifetime"]["wins"] = int(save["lifetime"]["wins"]) + 1

static func apply_puzzle(state: Dictionary, save: Dictionary, action: Dictionary) -> void:
	var kind: String = str(action["type"])
	if kind == "reset":
		state.merge({"positions": [[0, 0], [0, 2]], "moves": 0, "feedback": "Reset"}, true)
	elif kind == "move":
		var dx: float = float(action.get("dx", 0))
		var dy: float = float(action.get("dy", 0))
		if dx != floor(dx) or dy != floor(dy) or abs(dx) + abs(dy) != 1:
			state["feedback"] = "Invalid direction"
			return
		var positions: Array = []
		var legal: bool = true
		for original in state["positions"]:
			var x: int = int(original[0]) + int(dx)
			var y: int = int(original[1]) + int(dy)
			positions.append([x, y])
			if x < 0 or x >= 3 or y < 0 or y >= 3 or [x, y] == [1, 1]:
				legal = false
		if not legal:
			state["feedback"] = "Blocked"
			return
		state.merge({"positions": positions, "moves": int(state["moves"]) + 1,
			"feedback": "Moved"}, true)
		if positions == [[2, 0], [2, 2]]:
			win(state, save)
		elif int(state["moves"]) >= int(state["limit"]):
			state.merge({"phase": "lost", "feedback": "No moves left"}, true)

static func apply_action(state: Dictionary, save: Dictionary, action: Dictionary) -> void:
	var kind: String = str(action["type"])
	if kind == "input":
		var held: Array = []
		for key in action.get("keys", []):
			if key in ["left", "right", "up", "down", "veil"] and key not in held:
				held.append(key)
		held.sort()
		state["held"] = held
	elif kind == "tick":
		var dt: float = clampf(float(action.get("dt", 0)), 0.0, 0.25)
		var keys: Array = state["held"]
		var dx: int = int("right" in keys) - int("left" in keys)
		var dy: int = int("down" in keys) - int("up" in keys)
		var direction: Vector2 = Vector2(dx, dy).normalized()
		state["position"] = [clampf(float(state["position"][0]) + direction.x * 4.0 * dt, -2.0, 2.0),
			clampf(float(state["position"][1]) + direction.y * 4.0 * dt, -2.0, 2.0)]
		state["seconds"] = float(state["seconds"]) + dt
	elif kind == "collect":
		state["score"] = int(state["score"]) + 1
		if int(state["score"]) >= 3:
			win(state, save)
			state["held"] = []
	elif kind == "strike":
		var damage: int = clampi(int(action.get("amount", 0)), 0, 100)
		save["lifetime"]["damage_dealt"] = int(save["lifetime"]["damage_dealt"]) + damage
	elif kind == "hit":
		state["health"] = maxi(0, int(state["health"]) - maxi(0, int(action.get("amount", 0))))
		if int(state["health"]) == 0:
			state.merge({"phase": "lost", "held": [], "feedback": "Hull exhausted"}, true)

static func apply_management(state: Dictionary, save: Dictionary, action: Dictionary) -> void:
	var kind: String = str(action["type"])
	var resources: Dictionary = state["resources"]
	if kind in ["haul", "rest"]:
		var event: String = str(action.get("id", ""))
		if event.is_empty():
			state["feedback"] = "Action ID required"
			return
		if event in state["processed"]:
			state["feedback"] = "Already applied"
			return
		if kind == "haul":
			if int(resources["fuel"]) < 2 or int(resources["lift"]) < 1:
				state["feedback"] = "Insufficient resources"
				return
			resources["fuel"] = int(resources["fuel"]) - 2
			resources["lift"] = int(resources["lift"]) - 1
			resources["credits"] = int(resources["credits"]) + 3
		else:
			resources["fuel"] = mini(8, int(resources["fuel"]) + 1)
			resources["lift"] = mini(4, int(resources["lift"]) + 1)
		state["processed"].append(event)
		state["feedback"] = "Applied"
	elif kind == "end_day":
		if int(resources["credits"]) >= int(state["target"]):
			win(state, save)
		elif int(state["day"]) >= int(state["day_limit"]):
			state.merge({"phase": "lost", "feedback": "Contract expired"}, true)
		else:
			state["day"] = int(state["day"]) + 1
			state["feedback"] = "Next day"

static func apply(state: Dictionary, save: Dictionary, action: Dictionary) -> void:
	var mode: String = str(state["mode"])
	var kind: String = str(action["type"])
	if kind == "start":
		if state["phase"] != "playing":
			begin(state, save, mode)
		return
	if kind == "title":
		state.merge({"phase": "title", "feedback": "Ready"}, true)
		if mode == "action":
			state["held"] = []
		return
	if mode == "action" and kind in ["pause", "focus_lost"]:
		if state["phase"] == "playing":
			state.merge({"phase": "paused", "held": [], "feedback": "Paused"}, true)
		elif kind == "pause" and state["phase"] == "paused":
			state.merge({"phase": "playing", "held": [], "feedback": "Resumed"}, true)
		return
	if state["phase"] != "playing":
		return
	if mode == "puzzle":
		apply_puzzle(state, save, action)
	elif mode == "action":
		apply_action(state, save, action)
	elif mode == "management":
		apply_management(state, save, action)

static func respond(request: Dictionary) -> Dictionary:
	var mode: String = str(request["mode"])
	var save: Dictionary = normalized_save(request.get("save", {}))
	var state: Dictionary = {"mode": mode, "phase": "title", "feedback": "Ready"}
	for action in request.get("actions", []):
		apply(state, save, action)
	return {"state": state, "save": save}
