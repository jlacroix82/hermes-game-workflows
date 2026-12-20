extends Node3D
# Pier 07 dock delivery game for Godot 4.8

const BEACON_POS = Vector3(5, 0, 0)
const BEACON_RADIUS = 0.8
const PLAYER_START = Vector3(-5, 0, 0)
const SPEED_PER_SEC = 6.0
const TICK_HZ = 60.0

var player: CharacterBody3D = null
var won: bool = false
var hits: int = 0

var _courier_anim: AnimationPlayer = null
var _hud: Label = null


func _ready():
	_load_harbor()
	_add_light_environment()
	_add_camera()
	_build_dock()
	_build_barriers()
	_spawn_player()
	_build_beacon()
	_build_hud()
	reset_run()


func reset_run():
	if player != null:
		player.position = PLAYER_START
	won = false
	hits = 0
	if _courier_anim != null:
		_courier_anim.stop()
	_refresh_hud()


func advance(axis: Vector2):
	if won or player == null:
		return
	var mag: float = minf(axis.length(), 1.0)
	var dir := Vector2.ZERO
	if mag > 0.0:
		dir = axis.normalized()
	_move_axis(Vector3(dir.x, 0.0, dir.y) * (mag * SPEED_PER_SEC / TICK_HZ))
	_clamp_into_dock()
	if player.global_position.distance_to(BEACON_POS) <= BEACON_RADIUS:
		won = true
		if _courier_anim != null:
			_courier_anim.stop()
	_refresh_hud()


func _move_axis(motion: Vector3) -> void:
	if _courier_anim == null:
		_courier_anim = _find_anim_player(player)
	if motion == Vector3.ZERO and _courier_anim != null:
		_courier_anim.pause()
		return
	if _courier_anim != null and not _courier_anim.is_playing():
		for name in _courier_anim.get_animation_list():
			if name == "RESET":
				continue
			var anim = _courier_anim.get_animation(name)
			anim.loop_mode = Animation.LOOP_LINEAR
			_courier_anim.play(name)
			break
	var collision = player.move_and_collide(motion)
	if collision:
		hits += 1

func _clamp_into_dock():
	var p := player.global_position
	p.x = clampf(p.x, -6.5, 6.5)
	p.z = clampf(p.z, -2.5, 2.5)
	player.global_position = p


func _load_harbor():
	var f := FileAccess.open("res://harbor.json", FileAccess.READ)
	if f == null: return
	var raw: String = f.get_as_text()
	f.close()
	var data: Variant = JSON.parse_string(raw)
	if not (data is Array): return
	for item in data:
		if not (item is Array) or item.size() < 8: continue
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(item[3], item[4], item[5])
		mi.mesh = bm
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(item[6])
		if bool(item[7]):
			mat.emission_enabled = true
			mat.emission_energy_multiplier = 0.6
		mi.material_override = mat
		mi.position = Vector3(item[0], item[1], item[2])
		add_child(mi)


func _add_light_environment():
	var l := DirectionalLight3D.new()
	l.rotation_degrees = Vector3(-50, -35, 0)
	l.light_color = Color(1.0, 0.75, 0.5)
	l.shadow_enabled = true
	add_child(l)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color(0.95, 0.45, 0.25)
	sky.sky_horizon_color = Color(1.0, 0.65, 0.35)
	sky.ground_bottom_color = Color(0.35, 0.22, 0.15)
	sky.ground_horizon_color = Color(0.9, 0.55, 0.3)
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)


func _add_camera():
	var c := Camera3D.new()
	c.name = "IsoCamera"
	c.position = Vector3(10, 12, 15)
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.size = 22.0
	c.keep_aspect = Camera3D.KEEP_WIDTH
	add_child(c)
	c.look_at(Vector3.ZERO, Vector3.UP)


func _build_dock():
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(14.0, 6.0)
	mi.mesh = pm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.30, 0.31, 0.34)
	m.roughness = 0.85
	mi.material_override = m
	mi.position = Vector3(0, 0.0, 0)
	add_child(mi)


func _build_barriers():
	for bpos in [Vector3(-2.0, 1.0, 0.0), Vector3(2.0, 1.0, -1.6)]:
		var b := StaticBody3D.new()
		b.position = bpos
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(1, 2, 2)
		cs.shape = bs
		b.add_child(cs)
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(1, 2, 2)
		mi.mesh = bm
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(1.0, 0.5, 0.0)
		mi.material_override = mat
		b.add_child(mi)
		add_child(b)


func _spawn_player():
	player = CharacterBody3D.new()
	player.name = "Player"
	player.position = PLAYER_START
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.8, 1.9, 0.8)
	cs.shape = bs
	cs.position = Vector3(0, 0.95, 0)
	player.add_child(cs)
	var scene: PackedScene = load("res://courier.glb")
	if scene != null:
		var model: Node3D = scene.instantiate()
		model.name = "CourierModel"
		player.add_child(model)
	add_child(player)


func _find_anim_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer: return n
	for c in n.get_children():
		var found: AnimationPlayer = _find_anim_player(c)
		if found != null: return found
	return null


func _build_beacon():
	var cyl := CylinderMesh.new()
	cyl.top_radius = BEACON_RADIUS
	cyl.bottom_radius = BEACON_RADIUS
	cyl.height = 0.12
	var pad := MeshInstance3D.new()
	pad.mesh = cyl
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.1, 0.9, 1.0)
	mat.emission_enabled = true
	mat.emission_energy_multiplier = 1.6
	pad.material_override = mat
	pad.position = BEACON_POS + Vector3(0, 0.06, 0)
	add_child(pad)


func _build_hud():
	_hud = Label.new()
	_hud.name = "Hud"
	_hud.position = Vector2(14, 12)
	_hud.add_theme_font_size_override("font_size", 18)
	_hud.add_theme_color_override("font_color", Color(1, 0.95, 0.85))
	add_child(_hud)
	_refresh_hud()


func _refresh_hud():
	if _hud == null: return
	var lines := ["PIER 07"]
	if won:
		lines.append("DELIVERY COMPLETE")
	elif hits > 0:
		lines.append("HITS: %d" % hits)
	else:
		lines.append("Reach the cyan beacon")
	lines.append("Arrows to move  ·  R to restart")
	_hud.text = "\n".join(lines)
