// NIGHT CURRENT - Core driving logic (offline, procedural)
globalThis.drive = function(s, k, dt) {
  const TOP = 65, TOP_BOOST = 90;
  let targetTop = s.boost > 0 ? TOP_BOOST : TOP;

  // Steering with smoothing and bounds clamp +/-7 meters from centerline.
  const steerInput = (k.right ? 1 : 0) - (k.left ? 1 : 0);
  const maxSteer = 7;
  if (steerInput !== 0) {
    s.x += steerInput * 8 * dt; // lateral velocity scaled for control at speed
    if (s.x < -maxSteer) s.x = -maxSteer;
    if (s.x > maxSteer) s.x = maxSteer;
  } else {
    // Slight auto-center toward lane centers when not steering (feels premium).
    s.x *= 0.96;
    if (Math.abs(s.x) < 0.05) s.x = 0;
  }

  // Acceleration / braking / boost expends energy, regenerates passively.
  if (k.up) {
    s.speed += 20 * dt; // strong pull to top speed quickly
    s.time += dt;
  } else if (k.down) {
    s.speed -= 35 * dt;
    if (s.speed < 0) s.speed = 0;
  } else {
    s.speed -= 8 * dt;
    if (s.speed < 0) s.speed = 0;
  }

  // Boost: consume while active, regen slowly otherwise. Cap both ways.
  if (k.boost && s.boost > 0) {
    s.boost -= 0.4 * dt;
    if (s.boost < 0) s.boost = 0;
  } else {
    s.boost += 0.12 * dt;
    if (s.boost > 1) s.boost = 1;
  }

  // Apply speed cap using current state (non-penetrating).
  if (s.speed > targetTop) s.speed = targetTop;

  // Update distance traveled (meters).
  s.distance += s.speed * dt;

  // Hit timer decay (seconds). No permanent trap; decays to zero.
  if (s.hit > 0) {
    s.hit -= dt;
    if (s.hit < 0) s.hit = 0;
  }

  // Rival motion: travel forward ~30 m/s relative world; recycle when beyond camera.
  // Use simple z-update here; visuals handled in fleet/city files.
  for (let i = 0; i < s.rivals.length; i++) {
    const r = s.rivals[i];
    // Relative approach: assume rivals maintain their own lanes but move with flow.
    r.z += (30 - s.speed) * dt; // if player faster, they drift backward visually
    if (r.z > 10) r.z = -100;
  }

  // Win condition.
  if (s.distance >= 800 && !s.won) s.won = true;
};