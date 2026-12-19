// NIGHT CURRENT - Core driving logic (offline, procedural)
globalThis.drive = function(s, k, dt) {
  const TOP_NORMAL = 65;
  const TOP_BOOST = 90;

  // Acceleration / Braking / Boost energy management
  let topSpeed = TOP_NORMAL;
  if (k.boost && s.boost > 0.01) {
    s.boost -= 0.3 * dt;
    if (s.boost < 0) s.boost = 0;
    topSpeed = TOP_BOOST;
  } else if (!k.boost || s.boost <= 0.01) {
    s.boost += 0.08 * dt;
    if (s.boost > 1) s.boost = 1;
    topSpeed = TOP_NORMAL;
  }

  if (k.up) {
    s.speed += 25 * dt;
  } else if (k.down) {
    s.speed -= 40 * dt;
  } else {
    s.speed -= 10 * dt;
  }
  if (s.speed > topSpeed) s.speed = topSpeed;
  if (s.speed < 0) s.speed = 0;

  // Steering with smooth clamping to x range [-7, 7]
  let steerInput = (k.right ? 1 : 0) - (k.left ? 1 : 0);
  if (steerInput !== 0) {
    s.x += steerInput * 8 * dt;
    if (s.x > 7) s.x = 7;
    if (s.x < -7) s.x = -7;
  }

  // Update distance and time
  s.distance += s.speed * dt;
  s.time += dt;

  // Rival movement: relative speed calculation (approximate traffic flow at ~30m/s absolute)
  // We use player's current speed delta for the rival update as requested.
  // Using a base "traffic velocity" assumption that makes them visible/recyclable nicely.
  for (let i = 0; i < s.rivals.length; i++) {
    let r = s.rivals[i];
    // Relative physics: rivals travel forward slower than max boost but faster than coasting.
    // Formula per instruction: (s.speed - 30) * dt affects world Z relative to camera? 
    // Actually standard racing relative: z_new = z_old + (rival_speed - player_speed)*dt.
    // Assuming rivals move at absolute ~30m/s in world space.
    r.z += (s.speed - 30) * dt;

    // Recycle when passing behind camera threshold
    if (r.z > 10) {
      r.z = -120; 
    }
  }

  // Collision detection and response
  // Check proximity against all rivals
  for (let i = 0; i < s.rivals.length; i++) {
    let r = s.rivals[i];
    let dx = Math.abs(s.x - r.x);
    let dz = Math.abs(r.z); 
    
    // Hit box check based on instructions: abs(x-r.x)<1.8 AND abs(r.z)<3.6
    if (dx < 1.8 && dz < 3.6) {
      // Only trigger hit if not already in cooldown state
      if (s.hit === 0) {
        s.hit = 1.5; // seconds of invulnerability/flash
        s.speed *= 0.4; // Instant slow down penalty
        
        // Push the rival away physically by resetting its Z position further back
        r.z = -150; 
        
        // Add some lateral jitter on impact (optional polish)
        // s.x += (Math.random() - 0.5) * 0.5; 
      }
    }
  }

  // Decay hit timer every frame regardless of collision check result above
  if (s.hit > 0) {
    s.hit -= dt;
    if (s.hit < 0) s.hit = 0;
  }

  // Win condition check
  if (s.distance >= 800 && !s.won) {
    s.won = true;
  }
};