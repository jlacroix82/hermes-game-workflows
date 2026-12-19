extends Node2D

const CANVAS_WIDTH: float = 1280.0
const CANVAS_HEIGHT: float = 720.0
const LANE_CENTERS_X: Array[float] = [360.0, 640.0, 920.0]
const PLAYER_Y_POS: float = 565.0

var tick:int = 0
var lane:int = 1
var score:int = 0
var hp:int = 3
var phase:String = "READY"

var player_visual_x:float = 640.0
var target_player_x:float = 640.0
var wing_flap_timer:float = 0.0
var damage_anim_timer:float = 0.0
var damage_flash_timer:float = 0.0
var reward_glow_timer:float = 0.0
var stars_entities:Array = []
var thorns_entities:Array = []
var particles_system:Array = []
var floating_texts:Array = []

func _ready():
	_reset_game_state()

func _input(event):
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ENTER:
				if phase == "READY": 
					phase = "PLAY"
			KEY_R:
				_reset_game_state()
			KEY_LEFT:
				if phase == "PLAY" and lane > 0: 
					lane -= 1
					target_player_x = LANE_CENTERS_X[lane]
			KEY_RIGHT:
				if phase == "PLAY" and lane < 2: 
					lane += 1
					target_player_x = LANE_CENTERS_X[lane]

func _physics_process(delta):
	if phase != "PLAY": return
	
	tick += 1
	wing_flap_timer += delta * 15.0
	if damage_anim_timer > 0: damage_anim_timer -= delta
	if damage_flash_timer > 0: damage_flash_timer -= delta
	if reward_glow_timer > 0: reward_glow_timer -= delta
	
	player_visual_x = lerp(player_visual_x, target_player_x, 0.1)
	
	# Spawn gates based on exact ticks (first gate at tick 1, then every 120 ticks)
	if (tick >= 1) and ((tick - 1) % 120 == 0):
		var gate_idx = int((tick - 1) / 120)
		if gate_idx < GAME_SCHEDULE_SIZE:
			var s_lane:int = GAME_SCHEDULE_LANES[gate_idx]
			stars_entities.append({"l": s_lane, "y": -50.0})
			for t_l in range(3):
				if t_l != s_lane:
					thorns_entities.append({"l": t_l, "y": -50.0})
	
	_update_moving_entities(delta)
	_check_win_loss_conditions()
	queue_redraw()

func _reset_game_state():
	tick = 0
	lane = 1
	score = 0
	hp = 3
	phase = "READY"
	stars_entities.clear()
	thorns_entities.clear()
	particles_system.clear()
	floating_texts.clear()
	player_visual_x = 640.0
	target_player_x = 640.0
	damage_anim_timer = 0.0
	damage_flash_timer = 0.0
	reward_glow_timer = 0.0

func _update_moving_entities(delta):
	var move_speed:float = (PLAYER_Y_POS + 50.0) / 2.0 # pixels per tick for exact arrival at PLAYER_Y_POS
	
	for i in range(stars_entities.size()):
		stars_entities[i].y += move_speed * delta
	if stars_entities.size() > 0 and stars_entities[0].y > CANVAS_HEIGHT:
		stars_entities.remove_at(0)
		
	for i in range(thorns_entities.size()):
		thorns_entities[i].y += move_speed * delta
	if thorns_entities.size() > 0 and thorns_entities[0].y > CANVAS_HEIGHT:
		thorns_entities.remove_at(0)
		
	for i in range(particles_system.size()):
		var p = particles_system[i]
		p.x += p.vx * delta
		p.y += p.vy * delta
		p.l -= delta
	if particles_system.size() > 0 and particles_system[0].l <= 0:
		particles_system.remove_at(0)
		
	for i in range(floating_texts.size()):
		var t = floating_texts[i]
		t.y -= 40.0 * delta
		t.l -= delta
	if floating_texts.size() > 0 and floating_texts[0].l <= 0:
		floating_texts.remove_at(0)
	
	if tick % 120 == 0 and tick > 0 and tick <= 960:
		var g_idx = int(tick/120) - 1
		if g_idx >= 0 and g_idx < GAME_SCHEDULE_SIZE:
			var safe_l = GAME_SCHEDULE_LANES[g_idx]
			if lane == safe_l:
				score += 1
				reward_glow_timer = 0.3
				_create_reward_visuals(LANE_CENTERS_X[lane], PLAYER_Y_POS)
			else:
				hp -= 1
				damage_flash_timer = 0.2
				damage_anim_timer = 0.5
				_create_damage_visuals(LANE_CENTERS_X[lane], PLAYER_Y_POS)

const GAME_SCHEDULE_SIZE:int = 8
const GAME_SCHEDULE_TICKS:Array[int] = [120, 240, 360, 480, 600, 720, 840, 960]
const GAME_SCHEDULE_LANES:Array[int] = [0, 1, 2, 1, 0, 1, 2, 1]

func _check_win_loss_conditions():
	if hp <= 0: phase = "LOST"
	elif tick >= 960: phase = "WON"

func _create_reward_visuals(x_pos, y_pos):
	floating_texts.append({"t":"+1", "x":x_pos, "y":y_pos-20.0, "c":Color(0.1, 1.0, 0.3), "l":1.5})
	for i in range(12):
		var angle = randf() * TAU
		var speed = randf_range(150.0, 300.0)
		particles_system.append({
			"x":x_pos, "y":y_pos,
			"vx":cos(angle)*speed, "vy":sin(angle)*speed - 100.0,
			"c":Color(0.1, 1.0, 0.3), "l":1.0
		})

func _create_damage_visuals(x_pos, y_pos):
	floating_texts.append({"t":"-1", "x":x_pos, "y":y_pos-20.0, "c":Color(1.0, 0.1, 0.1), "l":1.5})
	
func _draw_background_parallax():
	draw_rect(Rect2(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT), Color(0.02, 0.03, 0.08))
	var slow_scroll = fmod(tick * 1.5, CANVAS_HEIGHT)
	for k in range(3):
		var ty = fmod(slow_scroll*0.3 + k*250, CANVAS_HEIGHT)
		draw_arc(Vector2(200, ty), 100, PI, TAU, 16, Color(0.05, 0.06, 0.12), 30.0)
		draw_arc(Vector2(CANVAS_WIDTH-200, ty+150), 120, 0, PI, 16, Color(0.05, 0.06, 0.12), 30.0)
	var fast_scroll = fmod(tick * 4.0, CANVAS_HEIGHT)
	draw_polyline([Vector2(0,0), Vector2(40, fmod(fast_scroll,CANVAS_HEIGHT)), Vector2(0, CANVAS_HEIGHT)], Color(0.03, 0.06, 0.03), 50.0)
	draw_polyline([Vector2(CANVAS_WIDTH,0), Vector2(CANVAS_WIDTH-40, fmod(fast_scroll+200,CANVAS_HEIGHT)), Vector2(CANVAS_WIDTH, CANVAS_HEIGHT)], Color(0.03, 0.06, 0.03), 50.0)

func _draw_track_guides():
	for i in range(3):
		draw_line(Vector2(LANE_CENTERS_X[i], 0), Vector2(LANE_CENTERS_X[i], CANVAS_HEIGHT), Color(0.15, 0.18, 0.25, 0.3), 2.0)

func _draw_thorn_hazards():
	for t in thorns_entities:
		var tx = LANE_CENTERS_X[t.l]
		var pts = PackedVector2Array([
			Vector2(tx-18, t.y-20), Vector2(tx+18, t.y-20),
			Vector2(tx+12, t.y+25), Vector2(tx, t.y+40), Vector2(tx-12, t.y+25)
		])
		draw_colored_polygon(pts, Color(0.6, 0.1, 0.1))
		draw_polyline(PackedVector2Array([pts[0], pts[1], pts[2], pts[3], pts[4], pts[0]]), Color(0.9, 0.2, 0.2), 2.0)

func _draw_luminous_stars():
	for s in stars_entities:
		var pos = Vector2(LANE_CENTERS_X[s.l], s.y)
		draw_circle(pos, 14, Color(1.0, 1.0, 0.8))
		draw_circle(pos, 22, Color(1.0, 0.9, 0.4, 0.3))
		draw_arc(pos, 22, 0, TAU, 16, Color(1.0, 0.8, 0.0), 3.0)

func _draw_effects_overlay():
	for p in particles_system:
		draw_circle(Vector2(p.x, p.y), 4.0, Color(p.c.r, p.c.g, p.c.b, p.l))
	
	for ft in floating_texts:
		draw_rect(Rect2(ft.x-30, ft.y-15, 60, 25), Color(0,0,0,0.6))
		draw_string(ThemeDB.fallback_font, Vector2(ft.x-30, ft.y+5), ft.t, HORIZONTAL_ALIGNMENT_CENTER, 60, 20, ft.c)

func _draw_ui_interface():
	draw_rect(Rect2(0, 0, CANVAS_WIDTH, 60), Color(0, 0, 0, 0.6))
	draw_string(ThemeDB.fallback_font, Vector2(30, 42), "SCORE: %d" % score, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color.WHITE)
	
	for i in range(hp):
		draw_circle(Vector2(CANVAS_WIDTH - 160 - (i*35), 30), 12, Color(1.0, 0.2, 0.2))
		draw_arc(Vector2(CANVAS_WIDTH - 160 - (i*35), 30), 12, 0, TAU, 16, Color.WHITE, 2.0)
	
	if phase != "PLAY":
		draw_rect(Rect2(0,0,CANVAS_WIDTH,CANVAS_HEIGHT), Color(0,0,0,0.8))
		if phase == "READY":
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2), "LUMEN DRIFT", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 60, Color.WHITE)
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2 + 60), "PRESS ENTER TO START", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 24, Color(0.5, 0.8, 1.0))
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2 + 100), "ARROWS MOVE | R RESET", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 20, Color.GRAY)
		elif phase == "WON":
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2), "VICTORY!", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 50, Color(0.2, 1.0, 0.4))
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2 + 50), "SCORE: %d / 8 STARS" % score, HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 24, Color.WHITE)
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2 + 90), "PRESS R TO PLAY AGAIN", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 20, Color.GRAY)
		elif phase == "LOST":
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2), "DEFEATED", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 50, Color(1.0, 0.3, 0.3))
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2 + 50), "THE THORNS CLAIMED YOU", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 24, Color.WHITE)
			draw_string(ThemeDB.fallback_font, Vector2(0, CANVAS_HEIGHT/2 + 90), "PRESS R TO RETRY", HORIZONTAL_ALIGNMENT_CENTER, CANVAS_WIDTH, 20, Color.GRAY)

func _draw():
	_draw_background_parallax()
	_draw_track_guides()
	_draw_thorn_hazards()
	_draw_luminous_stars()
	_draw_player_avatar()
	_draw_effects_overlay()
	_draw_ui_interface()

func _draw_player_avatar():
	var center = Vector2(player_visual_x, PLAYER_Y_POS)
	var flap_val = sin(wing_flap_timer) * 0.5 + 0.5
	
	# Damage jitter animation
	var jitter_offset = Vector2.ZERO
	if damage_anim_timer > 0:
		jitter_offset.x = randf_range(-4.0, 4.0)
		jitter_offset.y = randf_range(-4.0, 4.0)
	
	# Constant visual indicator beneath avatar (high contrast against background)
	var ind_color = Color(0.0, 0.8, 1.0, 0.8) # Bright cyan
	if damage_flash_timer > 0: 
		ind_color = Color(1.0, 0.0, 0.0, 0.9) # Flash red on damage
	
	draw_circle(Vector2(center.x, PLAYER_Y_POS + 35), 25.0, Color(0.0, 0.0, 0.0, 0.6))
	draw_arc(Vector2(center.x, PLAYER_Y_POS + 35), 25.0, 0, TAU, 32, ind_color, 4.0)
	
	var span = 70.0
	var lift = 25.0 * flap_val
	
	# Wing polygons with high contrast outlines for distinct silhouette
	var wing_pts_l = PackedVector2Array([
		center+jitter_offset+Vector2(-10, -5), 
		center+jitter_offset+Vector2(-span,-lift-20), 
		center+jitter_offset+Vector2(-span*0.7, 20)
	])
	var wing_pts_r = PackedVector2Array([
		center+jitter_offset+Vector2(10, -5), 
		center+jitter_offset+Vector2(span,-lift-20), 
		center+jitter_offset+Vector2(span*0.7, 20)
	])
	
	draw_colored_polygon(wing_pts_l, Color(0.9, 0.95, 1.0, 0.9))
	draw_polyline(PackedVector2Array([wing_pts_l[0], wing_pts_l[1], wing_pts_l[2], wing_pts_l[0]]), Color(0.1, 0.2, 0.4), 3.0)
	
	draw_colored_polygon(wing_pts_r, Color(0.9, 0.95, 1.0, 0.9))
	draw_polyline(PackedVector2Array([wing_pts_r[0], wing_pts_r[1], wing_pts_r[2], wing_pts_r[0]]), Color(0.1, 0.2, 0.4), 3.0)
	
	# Body
	draw_circle(center+jitter_offset, 12.0, Color(1.0, 1.0, 1.0))
	draw_arc(center+jitter_offset, 12.0, 0, TAU, 24, Color(0.0, 0.0, 0.0), 2.0)
	
	# Antennae with movement
	draw_line(center+jitter_offset+Vector2(-4, -6), center+jitter_offset+Vector2(-8, -14), Color(0.8, 0.9, 1.0), 2.0)
	draw_line(center+jitter_offset+Vector2(4, -6), center+jitter_offset+Vector2(8, -14), Color(0.8, 0.9, 1.0), 2.0)