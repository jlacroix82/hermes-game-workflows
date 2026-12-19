// NIGHT CURRENT - Drive Specialist Module
// Vehicle physics, steering, boosting, collision, rivals, race completion

function drive(s, k, dt) {
    // Update time for potential effects/trails
    s.time += dt;
    
    // Steering input (clamped to +/- 7 units per second)
    let steerInput = 0;
    if (k.left) steerInput -= 7;
    if (k.right) steerInput += 7;
    s.x += steerInput * dt * 12; // Smoothed movement factor
    
    // Clamp position to road bounds (-8 to 8)
    s.x = Math.max(-8, Math.min(8, s.x));
    
    // Acceleration and braking
    const maxSpeed = 65;
    const boostMax = 90;
    const accelRate = 30;
    const brakeRate = 50;
    const friction = 0.98;
    
    if (k.up) {
        s.speed += accelRate * dt;
    } else if (k.down) {
        s.speed -= brakeRate * dt;
    } else {
        s.speed *= friction;
    }
    
    // Boosting mechanics
    if (k.boost && s.boost > 0) {
        const currentMax = boostMax;
        s.speed = Math.min(s.speed + accelRate * dt * 1.5, currentMax);
        s.boost -= 0.4 * dt;
        s.boost = Math.max(0, s.boost);
    } else {
        // Regenerate boost when not in use
        s.boost += 0.15 * dt;
        s.boost = Math.min(1, s.boost);
        s.speed = Math.min(s.speed, maxSpeed);
    }
    
    // Ensure speed stays within valid range
    s.speed = Math.max(0, s.speed);
    
    // Distance tracking
    s.distance += s.speed * dt;
    
    // Rival movement (travel at ~30 m/s relative to player)
    const rivalSpeed = 30;
    for (let i = 0; i < s.rivals.length; i++) {
        const r = s.rivals[i];
        r.z += (rivalSpeed - s.speed) * dt;
        
        // Recycle rivals when they pass behind camera
        if (r.z > 10) {
            r.z = -100 - Math.random() * 50;
            r.x = (Math.random() - 0.5) * 14;
        }
    }
    
    // Collision detection with rivals
    const hitCooldown = 2.0; // Seconds before next collision check
    const collisionRange = 1.5;
    
    if (s.hit <= 0) {
        for (let i = 0; i < s.rivals.length; i++) {
            const r = s.rivals[i];
            const dx = s.x - r.x;
            const dz = 0 - r.z; // Player is always at z=0
            
            // Check distance (simplified box collision)
            if (Math.abs(dx) < collisionRange && Math.abs(dz) < collisionRange) {
                // Slow down on collision
                s.speed *= 0.6;
                s.hit = hitCooldown;
                
                // Push apart slightly
                s.x += dx * 0.3;
                s.x = Math.max(-8, Math.min(8, s.x));
                break;
            }
        }
    } else {
        // Decay hit timer
        s.hit -= dt;
        s.hit = Math.max(0, s.hit);
    }
    
    // Win condition: finish at 800 meters
    if (s.distance >= 800) {
        s.won = true;
    }
}