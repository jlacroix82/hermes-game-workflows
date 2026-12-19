extends Node2D

# LUMEN DRIFT - A luminous moth collecting stars between thorn gates in a moonlit forest.
# Procedural art, three-lane arcade rhythm. All drawing via _draw().

const TICKS_PER_GATE: int = 120
const TOTAL_TICKS: int = 960
const APPROACH_TICKS: float = 120.0 # objects enter 120 ticks before arrival
var tick:int = 0
var lane:int = 1
var score:int = 0
var hp:int = 3
var phase:String = "READY"
var player_y:float = 565.0
var lane_centers:Array = [360.0, 640.0, 920.0]
var target_lanes:Array = [0, 1, 2, 1, 0, 1, 2, 1]
var active_objects:Array = []
var particles:Array = []
var glow_pulse:float = 0.0
var star_rotation:float = 0.0
var gate_offset:float = 0.0
var damage_flash:float = 0.0
var shake_x:float = 0.0
var shake_y:float = 0.0
var bg_tree_shift:float = 0.0

func start_game():
	phase = "PLAY"
	active_objects.clear()
	particles.clear()
	tick = 0
	score = 0
	hp = 3
	lane = 1
	damage_flash = 0.0
	shake_x = 0.0
	shake_y = 0.0
	
	# Pre-schedule ALL gates so they exist from tick 0 with proper spawn_tick values
	schedule_all()

func reset_game():
	phase = "READY"
	active_objects.clear()
	particles.clear()
	tick = 0
	score = 0
	hp = 3
	lane = 1
	damage_flash = 0.0
	shake_x = 0.0
	shake_y = 0.0

func move_lane(direction:int):
	lane = clampi(lane + direction, 0, 2)

func spawn_object(target_tick:int, obj_lane:int, kind:String):
	# Spawn at y=-80; age tracking ensures processing at exact arrival tick.
	var travel_distance:float = player_y - (-80.0)
	var speed_per_tick:float = travel_distance / 120.0
	active_objects.append({
		"spawn_tick":target_tick - 120,
		"lane":obj_lane,
		"type":kind,
		"y":-80.0,
		"speed":speed_per_tick,
		"age":0
	})

func schedule_all():
	# Contract: Gates arrive at ticks 120, 240, 360, 480, 600, 720, 840, 960
	# First gate spawns at tick 0 so target_tick = 0 + 120 = 120 exactly
	for i in range(8):
		var spawn_tick:int = i * TICKS_PER_GATE
		
		active_objects.append({
			"spawn_tick": spawn_tick, 
			"lane": target_lanes[i], 
			"type": "star", 
			"y": -80.0, 
			"speed": (player_y + 80.0) / float(TICKS_PER_GATE), 
			"age": 0
		})
		
		for l in range(3):
			if l != target_lanes[i]:
				active_objects.append({
					"spawn_tick": spawn_tick, 
					"lane": l, 
					"type": "thorn", 
					"y": -80.0, 
					"speed": (player_y + 80.0) / float(TICKS_PER_GATE), 
					"age": 0
				})

func _physics_process(delta):
	glow_pulse += delta * 3.0
	star_rotation += delta * 2.0
	bg_tree_shift += delta * 15.0
	
	if damage_flash > 0.0:
		damage_flash -= delta * 2.0
	
	shake_x = lerp(shake_x, 0.0, delta * 10.0)
	shake_y = lerp(shake_y, 0.0, delta * 10.0)
	
	if phase == "PLAY":
		tick += 1
		
		var i:int = 0
		while i < active_objects.size():
			var obj:Dictionary = active_objects[i]
			
			# Update position based on progress from spawn to player
			var progress:float = float(tick - int(obj["spawn_tick"])) / float(int(APPROACH_TICKS))
			obj["y"] = -80.0 + (player_y + 80.0) * clamp(progress, 0.0, 1.0)
			
			var target_tick:int = int(obj["spawn_tick"]) + 120
			
			# Use explicit tick equality for scoring - process ONLY on exact arrival tick
			if tick == target_tick and int(obj.get("processed", false)) != 1:
				obj["processed"] = true
				
				# Only change score/hp if object is in player's current lane
				if obj["lane"] == lane:
					if obj["type"] == "star":
						score += 1
						emit_burst(lane_centers[obj["lane"]], player_y, Color(1.0, 0.95, 0.4), 12)
					elif obj["type"] == "thorn":
						hp -= 1
						trigger_damage_feedback()
						
				# Remove at arrival after scoring
				active_objects.remove_at(i)
				continue
			
			# Skip processing if not spawned yet or already past spawn time (safety check)
			if tick < int(obj["spawn_tick"]):
				i += 1
				continue
			
			if obj["y"] > 800.0:
				active_objects.remove_at(i)
			else:
				i += 1
	
	if phase == "PLAY" and hp <= 0:
		phase = "LOST"
	
	if phase == "PLAY" and tick >= TOTAL_TICKS and hp > 0:
		phase = "WON"
	
	update_particles()
	queue_redraw()

func trigger_damage_feedback():
	damage_flash = 1.0
	shake_x = randf_range(-8.0, 8.0)
	shake_y = randf_range(-8.0, 8.0)

func emit_burst(x:float, y:float, col:Color, count:int):
	for i in range(count):
		var angle:float = randf() * TAU
		var spd:float = randf_range(40.0, 160.0)
		particles.append({
			"x":x, "y":y,
			"vx":cos(angle)*spd, "vy":sin(angle)*spd - 50.0,
			"life":1.0, "color":col
		})

func update_particles():
	for i in range(particles.size()-1, -1, -1):
		var p:Dictionary = particles[i]
		p["x"] += p["vx"] * get_physics_process_delta_time()
		p["y"] += p["vy"] * get_physics_process_delta_time()
		p["vy"] += 200.0 * get_physics_process_delta_time() # Gravity-ish
		p["life"] -= get_physics_process_delta_time() * 1.5
		if p["life"] <= 0.0:
			particles.remove_at(i)

func _input(event):
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ENTER:
				if phase != "PLAY":
					start_game()
			KEY_R:
				reset_game()
			KEY_LEFT:
				if phase == "PLAY":
					move_lane(-1)
			KEY_RIGHT:
				if phase == "PLAY":
					move_lane(1)

func _draw():
	# Transform for screen shake
	draw_set_transform(Vector2(shake_x, shake_y), 0.0, Vector2(1,1))
	
	# --- BACKGROUND LAYER ---
	draw_rect(Rect2(0, 0, 1280, 720), Color(0.04, 0.06, 0.12))
	
	# Distant moon glow
	draw_circle(Vector2(1000, 150), 180.0, Color(0.3, 0.4, 0.6, 0.1))
	draw_circle(Vector2(1000, 150), 120.0, Color(0.5, 0.6, 0.8, 0.2))
	
	# Scrolling trees (parallax depth)
	for layer_idx in range(3):
		var alpha_base:float = 0.35 - layer_idx * 0.1
		var speed_mult:float = 1.0 + layer_idx * 0.5
		var x_off:float = bg_tree_shift * speed_mult
		var tree_h:float = 200.0 + layer_idx * 80.0
		var trunk_w:float = 12.0 - layer_idx * 2.0
		
		for t_i in range(10):
			var tx:float = fmod(float(t_i) * 180.0 - x_off, 1280.0)
			var ty:float = 720.0 - tree_h
			# Trunk
			draw_rect(Rect2(tx, ty, trunk_w, tree_h), Color(0.02, 0.03, 0.06, alpha_base))
			# Branches/Foliage hints
			draw_line(Vector2(tx, ty+40), Vector2(tx-30, ty+20), Color(0.02, 0.03, 0.06, alpha_base), 2.0)
			draw_line(Vector2(tx+trunk_w, ty+60), Vector2(tx+trunk_w+30, ty+40), Color(0.02, 0.03, 0.06, alpha_base), 2.0)

	# Floating dust motes / stars background
	for i in range(40):
		var sx:float = fmod(i * 137.5 + tick * 0.3, 1280.0)
		var sy:float = fmod(float(i) * 73.2, 500.0) + 100.0
		var bright:float = 0.3 + sin(glow_pulse * 0.5 + i) * 0.2
		draw_circle(Vector2(sx, sy), 1.5, Color(0.8, 0.9, 1.0, bright))

	# --- GROUND / PATH ---
	draw_rect(Rect2(0, 600, 1280, 120), Color(0.06, 0.08, 0.15, 0.5))
	# Lane dividers (subtle)
	for c_x in lane_centers:
		draw_line(Vector2(c_x, 600), Vector2(c_x, 720), Color(0.2, 0.3, 0.5, 0.3), 2.0)
	
	# --- GAME OBJECTS ---
	if phase == "PLAY" or phase == "READY":
		draw_objects()
		draw_player_moth()
		draw_particles()
	
	# --- UI OVERLAYS ---
	draw_ui()
	
	# Damage Flash Overlay
	if damage_flash > 0.0:
		draw_rect(Rect2(0, 0, 1280, 720), Color(1.0, 0.2, 0.2, damage_flash * 0.4))
		
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func draw_objects():
	# Sort by Y for proper overlapping
	active_objects.sort_custom(func(a, b): return a["y"] < b["y"])
	
	for obj in active_objects:
		var ox:float = lane_centers[obj["lane"]]
		var oy:float = obj["y"]
		
		if obj["type"] == "star":
			draw_star_premium(ox, oy)
		else:
			draw_thorn_cluster(ox, oy)

func draw_star_premium(x:float, y:float):
	# Outer pulsing halo
	var pulse:float = 1.0 + sin(star_rotation * 2.0) * 0.3
	draw_circle(Vector2(x, y), 25.0 * pulse, Color(1.0, 0.9, 0.3, 0.1))
	draw_circle(Vector2(x, y), 18.0 * pulse, Color(1.0, 0.9, 0.3, 0.2))
	
	# Core star shape (rotating)
	var pts := PackedVector2Array()
	for i in range(10):
		var ang:float = star_rotation + (float(i)/10.0) * TAU
		var r:float = 14.0 if i % 2 == 0 else 7.0
		pts.append(Vector2(x + cos(ang)*r, y + sin(ang)*r))
	draw_colored_polygon(pts, Color(1.0, 0.95, 0.5))
	draw_circle(Vector2(x, y), 6.0, Color(1.0, 1.0, 0.9, 0.8)) # Bright center

func draw_thorn_cluster(x:float, y:float):
	# Menacing dark red/black spikes with subtle glow
	var base_col := Color(0.4, 0.05, 0.05, 0.9)
	var tip_col := Color(0.8, 0.1, 0.1, 0.9)
	
	# Central spike
	draw_line(Vector2(x, y-18), Vector2(x, y+12), base_col, 4.0)
	draw_circle(Vector2(x, y-18), 4.0, tip_col)
	
	# Side spikes (angled)
	for s_dir in [-1.0, 1.0]:
		draw_line(Vector2(x, y-5), Vector2(x + s_dir*14, y-14), base_col, 3.0)
		draw_circle(Vector2(x + s_dir*14, y-14), 3.0, tip_col)
		draw_line(Vector2(x, y+5), Vector2(x + s_dir*12, y+10), base_col, 3.0)
		draw_circle(Vector2(x + s_dir*12, y+10), 3.0, tip_col)

func draw_player_moth():
	var mx:float = lane_centers[lane]
	var my:float = player_y
	
	# Dynamic wing animation based on speed/tick
	var flap_speed:float = 0.4 if phase == "PLAY" else 0.15
	var flap_amt:float = sin(glow_pulse * 10.0 * flap_speed) * (0.4 if phase=="PLAY" else 0.15)
	var body_tilt:float = sin(tick * 0.1) * 0.05
	
	# Glow aura around moth
	var aura_r:float = 35.0 + sin(glow_pulse)*5.0
	draw_circle(Vector2(mx, my), aura_r, Color(0.6, 0.8, 1.0, 0.15))
	draw_circle(Vector2(mx, my), 25.0, Color(0.7, 0.9, 1.0, 0.2))
	
	# Wings (Left and Right mirrored)
	for side in [-1.0, 1.0]:
		var w_pts := PackedVector2Array()
		var wx_off:float = side * (10.0 + flap_amt * 20.0)
		w_pts.append(Vector2(mx, my)) # Base near body
		w_pts.append(Vector2(mx + wx_off, my - 18 - flap_amt*10)) # Top tip
		w_pts.append(Vector2(mx + wx_off * 1.2, my + 5 + flap_amt*5)) # Mid outer
		w_pts.append(Vector2(mx + wx_off * 0.5, my + 15)) # Bottom inner
		# Draw semi-transparent wings
		draw_colored_polygon(w_pts, Color(0.7, 0.85, 1.0, 0.6))
		# Wing vein lines for detail
		draw_line(Vector2(mx, my), Vector2(mx + wx_off, my - 18 - flap_amt*10), Color(0.5, 0.7, 1.0, 0.8), 1.5)
		draw_line(Vector2(mx, my), Vector2(mx + wx_off*1.2, my + 5 + flap_amt*5), Color(0.5, 0.7, 1.0, 0.8), 1.5)

	# Body (Fuzzy thorax and segmented abdomen)
	draw_circle(Vector2(mx, my), 7.0, Color(0.9, 0.95, 1.0)) # Head/thorax
	draw_rect(Rect2(mx-4, my+5, 8, 12), Color(0.8, 0.85, 1.0)) # Abdomen
	
	# Antennae
	draw_line(Vector2(mx-2, my-6), Vector2(mx-8, my-14), Color(0.8, 0.9, 1.0), 1.5)
	draw_line(Vector2(mx+2, my-6), Vector2(mx+8, my-14), Color(0.8, 0.9, 1.0), 1.5)

func draw_particles():
	for p_dict in particles:
		var alpha:float = max(0.0, p_dict["life"])
		var sz:float = 4.0 * alpha
		draw_circle(Vector2(p_dict["x"], p_dict["y"]), sz, Color(p_dict["color"].r, p_dict["color"].g, p_dict["color"].b, alpha))

func draw_ui():
	var font:Font = ThemeDB.fallback_font
	
	if phase == "READY":
		draw_rect(Rect2(340, 250, 600, 220), Color(0.0, 0.0, 0.0, 0.7))
		draw_string(font, Vector2(0, 300), "LUMEN DRIFT", HORIZONTAL_ALIGNMENT_CENTER, 1280, 48, Color(0.9, 0.95, 1.0))
		draw_string(font, Vector2(0, 380), "Press ENTER to Start", HORIZONTAL_ALIGNMENT_CENTER, 1280, 20, Color(0.6, 0.8, 1.0))
		draw_string(font, Vector2(0, 420), "← → Switch Lanes | Collect Stars, Avoid Thorns", HORIZONTAL_ALIGNMENT_CENTER, 1280, 14, Color(0.5, 0.7, 0.9))
		
	elif phase == "PLAY":
		# HUD Panel Background
		draw_rect(Rect2(0, 0, 1280, 50), Color(0.0, 0.0, 0.0, 0.6))
		
		# Score Text
		draw_string(font, Vector2(20, 32), "SCORE: " + str(score), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(1.0, 1.0, 1.0))
		
		# Progress Bar (Bottom Center)
		var prog:float = float(tick) / float(TOTAL_TICKS)
		draw_rect(Rect2(540, 680, 200, 10), Color(0.2, 0.2, 0.3, 0.8))
		draw_rect(Rect2(540, 680, 200 * prog, 10), Color(0.5, 0.8, 1.0, 0.9))
		
		# HP Hearts (Top Right)
		for i in range(hp):
			draw_heart_ux(1150 + i * 35, 25, 12.0, Color(1.0, 0.3, 0.4))
			
		# Warning Telegraphs for upcoming danger
		for obj in active_objects:
			if obj["type"] == "thorn" and obj["y"] < 100.0 and obj["lane"] == lane:
				# Draw exclamation mark above the threatening lane
				draw_string(font, Vector2(0, 50), "!", HORIZONTAL_ALIGNMENT_CENTER, int(lane_centers[obj["lane"]] * 2.0), 30, Color(1.0, 0.2, 0.2, 0.8))

	elif phase == "WON" or phase == "LOST":
		draw_rect(Rect2(340, 250, 600, 220), Color(0.0, 0.0, 0.0, 0.8))
		var end_title := "VICTORY!" if phase == "WON" else "GAME OVER"
		var title_col := Color(1.0, 0.9, 0.3) if phase == "WON" else Color(1.0, 0.3, 0.3)
			
		draw_string(font, Vector2(0, 300), end_title, HORIZONTAL_ALIGNMENT_CENTER, 1280, 42, title_col)
		draw_string(font, Vector2(0, 360), "Score: " + str(score), HORIZONTAL_ALIGNMENT_CENTER, 1280, 22, Color(1.0, 1.0, 1.0))
		draw_string(font, Vector2(0, 400), "Press R to Restart", HORIZONTAL_ALIGNMENT_CENTER, 1280, 20, Color(0.6, 0.8, 1.0))

func draw_heart_ux(cx:float, cy:float, size:float, col:Color):
	# Two lobes and a triangle bottom
	draw_circle(Vector2(cx-size*0.35, cy), size*0.5, col)
	draw_circle(Vector2(cx+size*0.35, cy), size*0.5, col)
	var tri := PackedVector2Array([
		Vector2(cx-size*0.6, cy),
		Vector2(cx+size*0.6, cy),
		Vector2(cx, cy+size*0.8)
	])
	draw_colored_polygon(tri, col)
