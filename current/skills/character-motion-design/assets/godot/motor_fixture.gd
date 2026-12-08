extends SceneTree
## Root-owned, finite real-physics fixture. Run only on an authorized runner.
## In an isolated project, stage the motor at res://reference_motor_3d.gd.
## User args: 60|120, or --physics-fps=60|120; --motor-script=res://path.gd.
## External guarded execution and a process timeout remain required.
## API references: Godot 4 SceneTree.physics_frame and CharacterBody3D.

const DEFAULT_MOTOR: String = "res://reference_motor_3d.gd"
const MAX_TICKS: int = 4000
const SPEED_TOLERANCE: float = 0.10
var physics_fps: int = 60
var motor_path: String = DEFAULT_MOTOR
var motor_script: Script
var world: Node3D
var actor: CharacterBody3D
var ticks: int = 0
var failed: bool = false
var finished: bool = false
var checks: Array[Dictionary] = []


func _initialize() -> void:
	call_deferred("_run")


func _check(name: String, passed: bool, expected: Variant, observed: Variant) -> void:
	if finished:
		return
	checks.append({"name": name, "passed": passed, "expected": expected, "observed": observed})
	failed = failed or not passed


func _vec(value: Vector3) -> Array:
	return [value.x if is_finite(value.x) else null,
		value.y if is_finite(value.y) else null,
		value.z if is_finite(value.z) else null]


func _finish(reason: String = "completed") -> void:
	if finished:
		return
	finished = true
	if is_instance_valid(world):
		root.remove_child(world)
		world.free()
	print("RESULT_JSON ", JSON.stringify({
		"schema_version": 1, "fixture": "reference_motor_real_physics",
		"ok": not failed, "reason": reason, "physics_fps": physics_fps,
		"physics_ticks": ticks, "motor_script": motor_path,
		"synthetic_only": true, "checks": checks,
		"limitations": "Synthetic capsule/floor/wall physics checks; no visual, animation, traversal or game acceptance."}))
	quit(1 if failed else 0)


func _timeout() -> void:
	_check("internal_deadline", false, "finish within 30 real-time seconds", {"ticks": ticks})
	_finish("internal_deadline")


func _tick(body: CharacterBody3D, movement: Vector2 = Vector2.ZERO,
		camera_forward: Vector3 = Vector3.FORWARD, jump_pressed: bool = false,
		sprint: bool = false) -> void:
	if finished:
		return
	await physics_frame
	if finished:
		return
	ticks += 1
	if ticks > MAX_TICKS:
		_check("tick_budget", false, MAX_TICKS, ticks)
		_finish("tick_budget")
		return
	body.call("set_intent", movement, camera_forward, jump_pressed, sprint, false)
	body.call("motor_step", 1.0 / float(physics_fps))


func _advance(body: CharacterBody3D, seconds: float,
		movement: Vector2 = Vector2.ZERO, camera_forward: Vector3 = Vector3.FORWARD,
		sprint: bool = false) -> void:
	for index in range(ceili(seconds * float(physics_fps))):
		if finished:
			return
		await _tick(body, movement, camera_forward, false, sprint)


func _horizontal(body: CharacterBody3D) -> Vector3:
	var actual: Vector3 = body.get_real_velocity()
	return Vector3(actual.x, 0.0, actual.z)


func _new_actor(case_name: String) -> CharacterBody3D:
	if is_instance_valid(actor):
		world.remove_child(actor)
		actor.free()
	actor = motor_script.new() as CharacterBody3D
	# The tested motor is manually stepped; never also advance _physics_process.
	actor.set_physics_process(false)
	actor.name = "MotorBody"
	actor.position = Vector3(0.0, 1.15, 0.0)
	actor.collision_layer = 1
	actor.collision_mask = 1
	var capsule: CapsuleShape3D = CapsuleShape3D.new()
	capsule.radius = 0.3
	capsule.height = 1.8
	var collision: CollisionShape3D = CollisionShape3D.new()
	collision.shape = capsule
	actor.add_child(collision)
	world.add_child(actor)
	# Node entry can enable its built-in processing callback again.
	actor.set_physics_process(false)
	await _advance(actor, 0.35)
	_check(case_name + "/grounded_setup", actor.is_on_floor(), true, actor.is_on_floor())
	return actor


func _static_box(node_name: String, size: Vector3, center: Vector3) -> void:
	var body: StaticBody3D = StaticBody3D.new()
	body.name = node_name
	body.position = center
	body.collision_layer = 1
	body.collision_mask = 1
	var shape: BoxShape3D = BoxShape3D.new()
	shape.size = size
	var collision: CollisionShape3D = CollisionShape3D.new()
	collision.shape = shape
	body.add_child(collision)
	world.add_child(body)


func _run() -> void:
	# This fixture belongs in a clean project, not a game with autoload scripts.
	if root.get_child_count() != 0:
		_check("isolated_project", false, "no autoload/main-scene children", root.get_child_count())
		_finish("isolated_project_required")
		return
	for argument in OS.get_cmdline_user_args():
		if argument == "60" or argument == "120":
			physics_fps = int(argument)
		elif argument.begins_with("--physics-fps="):
			physics_fps = int(argument.get_slice("=", 1))
		elif argument.begins_with("--motor-script="):
			motor_path = argument.trim_prefix("--motor-script=")
		else:
			_check("arguments", false, "known fixture arguments", argument)
	if physics_fps not in [60, 120]:
		_check("physics_rate", false, [60, 120], physics_fps)
	if not motor_path.begins_with("res://") or not motor_path.ends_with(".gd"):
		_check("motor_path", false, "project-local .gd resource", motor_path)
	if failed:
		_finish("invalid_arguments")
		return
	Engine.physics_ticks_per_second = physics_fps
	Engine.time_scale = 1.0
	create_timer(30.0, true, false, true).timeout.connect(_timeout)
	motor_script = load(motor_path) as Script
	if motor_script == null or not motor_script.can_instantiate():
		_check("motor_load", false, "instantiable Script", motor_path)
		_finish("motor_load")
		return
	var probe: Object = motor_script.new()
	var valid_contract: bool = probe is CharacterBody3D and probe.has_method("set_intent") \
		and probe.has_method("motor_step") and probe.has_method("motion_snapshot")
	_check("motor_contract", valid_contract, "CharacterBody3D + three motor methods", valid_contract)
	probe.free()
	if not valid_contract:
		_finish("motor_contract")
		return
	world = Node3D.new()
	world.name = "SyntheticMotorFixture"
	root.add_child(world)
	_static_box("Floor", Vector3(100.0, 0.5, 100.0), Vector3(0.0, -0.25, 0.0))

	var body: CharacterBody3D = await _new_actor("analog")
	var defaults: Dictionary = {"walk_speed": 4.0, "sprint_speed": 7.0,
		"ground_acceleration": 20.0, "braking": 24.0, "gravity": 20.0,
		"jump_speed": 6.0, "coyote_time": 0.1, "jump_buffer_time": 0.1}
	for property_name in defaults:
		var observed: Variant = body.get(property_name)
		_check("default/" + property_name,
			observed is float and is_equal_approx(float(observed), float(defaults[property_name])),
			defaults[property_name], observed)
	await _advance(body, 0.6, Vector2(0.0, -0.25))
	var velocity: Vector3 = _horizontal(body)
	_check("analog_quarter_speed", absf(velocity.length() - 1.0) <= SPEED_TOLERANCE,
		{"speed": 1.0, "tolerance": SPEED_TOLERANCE}, {"speed": velocity.length(), "velocity": _vec(velocity)})
	_check("forward_input_sign", velocity.z < -0.9 and absf(velocity.x) < 0.05,
		"negative movement.y moves toward camera forward (-Z)", _vec(velocity))

	body = await _new_actor("diagonal")
	await _advance(body, 0.6, Vector2(1.0, -1.0))
	velocity = _horizontal(body)
	_check("diagonal_cap", absf(velocity.length() - 4.0) <= SPEED_TOLERANCE
		and velocity.x > 2.7 and velocity.z < -2.7,
		{"maximum_speed": 4.0, "diagonal_components": "equal +X/-Z"},
		{"speed": velocity.length(), "velocity": _vec(velocity)})

	body = await _new_actor("camera_basis")
	await _advance(body, 0.6, Vector2(0.0, -1.0), Vector3.RIGHT)
	velocity = _horizontal(body)
	_check("rotated_camera_forward", velocity.x > 3.9 and absf(velocity.z) < 0.05,
		"+X movement at walk speed", _vec(velocity))
	await _advance(body, 0.25, Vector2(0.0, -1.0), Vector3.UP)
	velocity = _horizontal(body)
	_check("vertical_camera_fallback", velocity.is_finite() and velocity.x > 3.9 and absf(velocity.z) < 0.05,
		"finite +X movement using last valid horizontal camera basis", _vec(velocity))
	await _advance(body, 0.25, Vector2(0.0, -1.0), Vector3.ZERO)
	velocity = _horizontal(body)
	_check("zero_camera_fallback", velocity.is_finite() and velocity.x > 3.9,
		"finite +X movement using last valid horizontal camera basis", _vec(velocity))

	body = await _new_actor("acceleration")
	await _advance(body, 0.1, Vector2(0.0, -1.0))
	var accelerated_speed: float = _horizontal(body).length()
	_check("bounded_ground_acceleration", absf(accelerated_speed - 2.0) <= SPEED_TOLERANCE,
		{"speed_after_0_1_seconds": 2.0, "acceleration": 20.0}, accelerated_speed)
	await _advance(body, 0.4, Vector2(0.0, -1.0))
	_check("walk_terminal_speed", absf(_horizontal(body).length() - 4.0) <= SPEED_TOLERANCE,
		4.0, _horizontal(body).length())
	var stop_origin: Vector3 = body.position
	await _advance(body, 0.1)
	var braking_speed: float = _horizontal(body).length()
	_check("bounded_braking", absf(braking_speed - 1.6) <= SPEED_TOLERANCE,
		{"speed_after_0_1_seconds": 1.6, "braking": 24.0}, braking_speed)
	await _advance(body, 0.3)
	var stop_distance: float = Vector2(body.position.x - stop_origin.x, body.position.z - stop_origin.z).length()
	_check("stop_without_drift", _horizontal(body).length() < 0.01 and stop_distance < 0.45,
		{"speed_less_than": 0.01, "distance_less_than": 0.45},
		{"speed": _horizontal(body).length(), "distance": stop_distance})

	body = await _new_actor("sprint")
	await _advance(body, 0.7, Vector2(0.0, -1.0), Vector3.FORWARD, true)
	_check("sprint_terminal_speed", absf(_horizontal(body).length() - 7.0) <= SPEED_TOLERANCE,
		7.0, _horizontal(body).length())

	body = await _new_actor("jump")
	var ground_y: float = body.position.y
	await _tick(body, Vector2.ZERO, Vector3.FORWARD, true)
	_check("jump_takeoff", not body.is_on_floor() and body.velocity.y > 5.5,
		{"airborne": true, "upward_speed_above": 5.5},
		{"on_floor": body.is_on_floor(), "velocity_y": body.velocity.y})
	var peak_rise: float = body.position.y - ground_y
	var takeoffs: int = 1 if not body.is_on_floor() else 0
	var previous_grounded: bool = body.is_on_floor()
	for index in range(ceili(1.25 * float(physics_fps))):
		if finished:
			return
		# Hold the same press throughout: it must not create a second jump.
		await _tick(body, Vector2.ZERO, Vector3.FORWARD, true)
		peak_rise = maxf(peak_rise, body.position.y - ground_y)
		if previous_grounded and not body.is_on_floor():
			takeoffs += 1
		previous_grounded = body.is_on_floor()
	_check("jump_arc", peak_rise > 0.70 and peak_rise < 1.10,
		{"peak_rise_range": [0.70, 1.10]}, peak_rise)
	_check("landing", body.is_on_floor() and absf(body.position.y - ground_y) < 0.03,
		{"grounded": true, "height_error_below": 0.03},
		{"grounded": body.is_on_floor(), "height_error": body.position.y - ground_y})
	_check("held_press_is_single_jump", takeoffs == 1, 1, takeoffs)

	_static_box("Wall", Vector3(0.5, 3.0, 6.0), Vector3(3.0, 1.5, 0.0))
	body = await _new_actor("wall")
	await _advance(body, 1.5, Vector2.RIGHT)
	var snapshot: Dictionary = body.call("motion_snapshot")
	var actual_speed: float = float(snapshot.get("actual_horizontal_speed", -1.0))
	var requested_speed: float = float(snapshot.get("requested_horizontal_speed", -1.0))
	_check("wall_blocks_body", body.is_on_wall() and body.position.x > 2.30 and body.position.x < 2.50,
		{"wall_contact": true, "center_x_range": [2.30, 2.50]},
		{"wall_contact": body.is_on_wall(), "position": _vec(body.position)})
	_check("snapshot_reports_collision_resolved_speed", actual_speed >= 0.0 and actual_speed < 0.10
		and absf(requested_speed - 4.0) < 0.01,
		{"actual_speed_below": 0.10, "requested_speed": 4.0},
		{"actual_speed": actual_speed, "requested_speed": requested_speed})
	_finish()
