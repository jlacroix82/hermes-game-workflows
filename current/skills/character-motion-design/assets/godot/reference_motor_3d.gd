extends CharacterBody3D
## Optional Godot 4 baseline, not a complete traversal or animation controller.
## The motor owns the CharacterBody3D and calls move_and_slide() once per step.
## There is no autostep, teleport, root-motion, traversal, or ragdoll support.
## Disable this motor before another system takes ownership of the body.
## Feed intent before physics; do not also move this body from an animation.

@export var walk_speed: float = 4.0
@export var sprint_speed: float = 7.0
@export var ground_acceleration: float = 20.0
@export var braking: float = 24.0
@export_range(0.0, 1.0, 0.01) var air_control: float = 0.35
@export var gravity: float = 20.0
@export var jump_speed: float = 6.0
@export var coyote_time: float = 0.1
@export var jump_buffer_time: float = 0.1

## Optional descendant Node3D containing the visual model, never this body.
## Its yaw is the only visual property this script writes.
@export var visual_path: NodePath = NodePath("")
@export var model_forward_positive_z: bool = false
@export var visual_turn_speed_degrees: float = 540.0

const DIRECTION_EPSILON_SQUARED: float = 0.000001
const MOTION_EPSILON: float = 0.01

var _movement_intent: Vector2 = Vector2.ZERO
var _camera_forward_intent: Vector3 = Vector3.FORWARD
var _last_camera_forward: Vector3 = Vector3.FORWARD
var _sprint_intent: bool = false
var _strafe_intent: bool = false
var _jump_press_latched: bool = false
var _jump_request_pending: bool = false
var _jump_buffer_remaining: float = 0.0
var _coyote_remaining: float = 0.0
var _jump_on_landing: bool = false
var _requested_horizontal_speed: float = 0.0
var _movement_state: StringName = &"falling"
var _visual: Node3D


func _init() -> void:
	floor_snap_length = 0.25
	floor_stop_on_slope = true


func _ready() -> void:
	if visual_path.is_empty():
		return
	var candidate: Node3D = get_node_or_null(visual_path) as Node3D
	if candidate != null and candidate != self and is_ancestor_of(candidate):
		_visual = candidate


## movement.x is right; movement.y < 0 is forward, matching
## Input.get_vector(left, right, forward, back). Analog magnitude is retained.
## camera_forward is world-space forward, e.g. -camera.global_basis.z.
## jump_pressed is an edge/event; consecutive true calls are latched as one
## press. Supply false between distinct presses. Unconsumed presses expire.
func set_intent(
	movement: Vector2,
	camera_forward: Vector3,
	jump_pressed: bool = false,
	sprint: bool = false,
	strafe: bool = false
) -> void:
	_movement_intent = movement.limit_length(1.0) if movement.is_finite() else Vector2.ZERO
	_camera_forward_intent = camera_forward if camera_forward.is_finite() else _last_camera_forward
	_sprint_intent = sprint
	_strafe_intent = strafe
	if jump_pressed and not _jump_press_latched:
		_jump_request_pending = true
	_jump_press_latched = jump_pressed


func _physics_process(delta: float) -> void:
	motor_step(delta)


## Normally called only by _physics_process(). A manual fixture must first
## disable automatic physics processing so it does not advance this twice.
func motor_step(delta: float) -> void:
	if not is_finite(delta) or delta <= 0.0:
		return

	var grounded_before_move: bool = is_on_floor()
	var fresh_jump_request: bool = _jump_request_pending
	_jump_request_pending = false
	if fresh_jump_request:
		_jump_buffer_remaining = maxf(jump_buffer_time, 0.0)
	var landing_request: bool = _jump_on_landing and grounded_before_move
	_jump_on_landing = false
	var wants_jump: bool = fresh_jump_request or _jump_buffer_remaining > 0.0 or landing_request

	if grounded_before_move:
		_coyote_remaining = maxf(coyote_time, 0.0)
	else:
		_coyote_remaining = maxf(_coyote_remaining - delta, 0.0)

	var camera_forward: Vector3 = _horizontal_camera_forward()
	var camera_right: Vector3 = camera_forward.cross(Vector3.UP)
	var requested_direction: Vector3 = camera_right * _movement_intent.x - camera_forward * _movement_intent.y
	var selected_speed: float = maxf(sprint_speed if _sprint_intent else walk_speed, 0.0)
	var target_horizontal_velocity: Vector3 = requested_direction * selected_speed
	_requested_horizontal_speed = target_horizontal_velocity.length()
	var horizontal_velocity: Vector3 = Vector3(velocity.x, 0.0, velocity.z)

	if grounded_before_move:
		var ground_rate: float = ground_acceleration if _movement_intent.length_squared() > DIRECTION_EPSILON_SQUARED else braking
		horizontal_velocity = horizontal_velocity.move_toward(target_horizontal_velocity, maxf(ground_rate, 0.0) * delta)
	elif _movement_intent.length_squared() > DIRECTION_EPSILON_SQUARED:
		# No-input air motion preserves momentum. Air input steers at a bounded
		# fraction of ground acceleration; it never assigns target speed directly.
		var air_rate: float = maxf(ground_acceleration, 0.0) * clampf(air_control, 0.0, 1.0)
		horizontal_velocity = horizontal_velocity.move_toward(target_horizontal_velocity, air_rate * delta)
	velocity.x = horizontal_velocity.x
	velocity.z = horizontal_velocity.z

	var jumped: bool = wants_jump and (grounded_before_move or _coyote_remaining > 0.0)
	if jumped:
		velocity.y = maxf(jump_speed, 0.0)
		# Consume both grace windows on takeoff; releasing/repressing during
		# the ascent cannot reuse this floor contact as a coyote jump.
		_coyote_remaining = 0.0
		_jump_buffer_remaining = 0.0
	elif grounded_before_move:
		if velocity.y < 0.0:
			velocity.y = 0.0
	else:
		velocity.y -= maxf(gravity, 0.0) * delta

	# velocity is units/second. move_and_slide applies the physics timestep;
	# multiplying velocity by delta here would apply delta twice.
	move_and_slide()

	# A valid buffered request which lands during this step is consumed on the
	# next grounded step. This preserves the landing even if its timer reaches
	# zero at this tick boundary, without a second move_and_slide call.
	if not jumped and wants_jump and not grounded_before_move and is_on_floor():
		_jump_on_landing = true
	_jump_buffer_remaining = maxf(_jump_buffer_remaining - delta, 0.0)

	_update_visual_yaw(requested_direction, camera_forward, delta)
	_update_movement_state()


## Snapshot of the last completed motor step. actual_horizontal_speed remains
## world-space collision-resolved speed, including moving-platform transport.
## For grounded gait/idle, prefer ground_relative_horizontal_speed when
## ground_relative_valid is true. Airborne relative velocity falls back to world
## velocity with validity false; platform channels are zero while airborne.
## This transport subtraction is a baseline, not full moving-platform acceptance.
## Qualify translating/rotating supports and platform entry/leave in the project.
func motion_snapshot() -> Dictionary:
	var actual_velocity: Vector3 = get_real_velocity()
	var grounded: bool = is_on_floor()
	var platform_velocity: Vector3 = get_platform_velocity() if grounded else Vector3.ZERO
	var ground_relative_velocity: Vector3 = actual_velocity - platform_velocity
	var world_horizontal_speed: float = Vector2(actual_velocity.x, actual_velocity.z).length()
	return {
		"requested_horizontal_speed": _requested_horizontal_speed,
		"actual_horizontal_speed": world_horizontal_speed,
		"world_horizontal_speed": world_horizontal_speed,
		"platform_velocity": platform_velocity,
		"platform_horizontal_speed": Vector2(platform_velocity.x, platform_velocity.z).length(),
		"ground_relative_velocity": ground_relative_velocity,
		"ground_relative_horizontal_speed": Vector2(ground_relative_velocity.x, ground_relative_velocity.z).length(),
		"ground_relative_valid": grounded,
		"on_floor": grounded,
		"velocity": velocity,
		"real_velocity": actual_velocity,
		"movement_state": _movement_state,
	}


func _horizontal_camera_forward() -> Vector3:
	var planar_forward: Vector3 = Vector3(_camera_forward_intent.x, 0.0, _camera_forward_intent.z)
	if planar_forward.length_squared() > DIRECTION_EPSILON_SQUARED:
		_last_camera_forward = planar_forward.normalized()
	# A nearly vertical camera retains its last valid planar heading. On the
	# first frame the fallback is world -Z, avoiding zero-length normalization.
	return _last_camera_forward


func _update_visual_yaw(requested_direction: Vector3, camera_forward: Vector3, delta: float) -> void:
	if not is_instance_valid(_visual):
		return
	var facing_direction: Vector3 = camera_forward if _strafe_intent else requested_direction
	if facing_direction.length_squared() <= DIRECTION_EPSILON_SQUARED:
		return
	var target_yaw: float = atan2(-facing_direction.x, -facing_direction.z)
	if model_forward_positive_z:
		target_yaw = atan2(facing_direction.x, facing_direction.z)
	var visual_rotation: Vector3 = _visual.global_rotation
	visual_rotation.y = rotate_toward(visual_rotation.y, target_yaw, deg_to_rad(maxf(visual_turn_speed_degrees, 0.0)) * delta)
	_visual.global_rotation = visual_rotation


func _update_movement_state() -> void:
	if not is_on_floor():
		_movement_state = &"rising" if velocity.y > MOTION_EPSILON else &"falling"
		return
	# Compare character movement with its supporting floor, so a stationary
	# rider is not classified as walking merely because the platform moves.
	var ground_relative_velocity: Vector3 = get_real_velocity() - get_platform_velocity()
	if Vector2(ground_relative_velocity.x, ground_relative_velocity.z).length() <= MOTION_EPSILON:
		_movement_state = &"idle"
	else:
		_movement_state = &"sprint" if _sprint_intent else &"walk"
