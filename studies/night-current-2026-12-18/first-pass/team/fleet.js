// fleet.js - NIGHT CURRENT Fleet Specialist Module (r170)
// Retro sports coupe builder with player + 3 rivals; returns per-frame updater

function fleet(scene) {
  const player = new THREE.Group();

  // Chassis: low wide body ~2m x 4m
  const chassisGeo = new THREE.BoxGeometry(2, 0.35, 4);
  const chassisMat = new THREE.MeshStandardMaterial({ color: 0xff2a6d, metalness: 0.75, roughness: 0.3 });
  const chassis = new THREE.Mesh(chassisGeo, chassisMat);
  chassis.position.y = 0.6;
  player.add(chassis);

  // Cockpit cabin: dark glass, set back slightly
  const cockpitGeo = new THREE.BoxGeometry(1.3, 0.55, 1.8);
  const cockpitMat = new THREE.MeshPhongMaterial({ color: 0x080818, transparent: true, opacity: 0.65 });
  const cockpit = new THREE.Mesh(cockpitGeo, cockpitMat);
  cockpit.position.set(0, 1.05, -0.4);
  player.add(cockpit);

  // Spoiler wing raised at rear edge
  const wingGeo = new THREE.BoxGeometry(1.6, 0.08, 0.35);
  const wingMat = new THREE.MeshPhongMaterial({ color: 0x1a1a2e });
  
  // Wing plate
  const wingPlate = new THREE.Mesh(wingGeo, wingMat);
  wingPlate.position.set(0, 1.15, 1.85);
  player.add(wingPlate);

  // Support struts from body to wing
  const strutGeo = new THREE.CylinderGeometry(0.03, 0.03, 0.25, 6);
  const strutL = new THREE.Mesh(strutGeo, wingMat);
  strutL.position.set(-0.75, 1.0, 1.85);
  player.add(strutL);
  const strutR = new THREE.Mesh(strutGeo, wingMat);
  strutR.position.set(0.75, 1.0, 1.85);
  player.add(strutR);

  // Tail light strip across rear bumper
  const tailLightStripGeo = new THREE.BoxGeometry(1.9, 0.08, 0.05);
  const redGlowMat = new THREE.MeshBasicMaterial({ color: 0xff0000 });
  const tailStrip = new THREE.Mesh(tailLightStripGeo, redGlowMat);
  tailStrip.position.set(0, 0.7, 1.98);
  player.add(tailStrip);

  // Round taillights on each side corner
  const roundTaillightGeo = new THREE.SphereGeometry(0.12, 8, 8);
  const leftTaillight = new THREE.Mesh(roundTaillightGeo, redGlowMat.clone());
  leftTaillight.position.set(-0.85, 0.65, 1.95);
  player.add(leftTaillight);
  const rightTaillight = new THREE.Mesh(roundTaillightGeo, redGlowMat);
  rightTaillight.position.set(0.85, 0.65, 1.95);
  player.add(rightTaillight);

  // Exhaust tips glowing cyan/blue pointing backward
  const exhaustTipGeo = new THREE.ConeGeometry(0.06, 0.25, 6);
  const cyanGlowMat = new THREE.MeshBasicMaterial({ color: 0x00ffff });
  
  const exLeft = new THREE.Mesh(exhaustTipGeo, cyanGlowMat);
  exLeft.rotation.x = Math.PI * 0.5; // point backward toward +Z
  exLeft.position.set(-0.45, 0.5, 1.85);
  player.add(exLeft);
  
  const exRight = new THREE.Mesh(exhaustTipGeo, cyanGlowMat);
  exRight.rotation.x = Math.PI * 0.5;
  exRight.position.set(0.45, 0.5, 1.85);
  player.add(exRight);

  // Underglow plane beneath car, emissive pink/purple
  const underglowGeo = new THREE.PlaneGeometry(2.4, 4.6);
  const underglowMat = new THREE.MeshBasicMaterial({ 
    color: 0xff1493, 
    transparent: true, 
    opacity: 0.55 
  });
  const underglowPlane = new THREE.Mesh(underglowGeo, underglowMat);
  underglowPlane.position.y = 0.08;
  underglowPlane.rotation.x = -Math.PI / 2; // face downward
  player.add(underglowPlane);

  // Wheels: four cylinders oriented horizontally (axis along X)
  const wheelRadius = 0.35;
  const wheelWidth = 0.25;
  const wheelGeo = new THREE.CylinderGeometry(wheelRadius, wheelRadius, wheelWidth, 12);
  const tireMat = new THREE.MeshPhongMaterial({ color: 0x0a0a12 });

  // Front-left wheel
  const wFL = new THREE.Mesh(wheelGeo, tireMat);
  wFL.rotation.z = Math.PI / 2; // rotate cylinder horizontal axis along X
  wFL.position.set(-1.05, 0.35, -1.3);
  player.add(wFL);

  // Front-right wheel
  const wFR = new THREE.Mesh(wheelGeo, tireMat);
  wFR.rotation.z = Math.PI / 2;
  wFR.position.set(1.05, 0.35, -1.3);
  player.add(wFR);

  // Rear-left wheel
  const wRL = new THREE.Mesh(wheelGeo, tireMat);
  wRL.rotation.z = Math.PI / 2;
  wRL.position.set(-1.05, 0.35, 1.3);
  player.add(wRL);

  // Rear-right wheel
  const wRR = new THREE.Mesh(wheelGeo, tireMat);
  wRR.rotation.z = Math.PI / 2;
  wRR.position.set(1.05, 0.35, 1.3);
  player.add(wRR);

  scene.add(player);

  // Rivals array: three distinct neon colors
  const rivalColors = [0x3a86ff, 0xfb5607, 0xb5e28f];
  const rivalCarGroups = [];

  for (let i = 0; i < 3; i++) {
    const rivalGroup = new THREE.Group();

    // Reuse same geometry shapes but unique colored material instance per rival
    const rChassis = new THREE.Mesh(chassisGeo, new THREE.MeshStandardMaterial({
      color: rivalColors[i], metalness: 0.75, roughness: 0.3
    }));
    rChassis.position.y = 0.6;
    rivalGroup.add(rChassis);

    const rCockpit = new THREE.Mesh(cockpitGeo, cockpitMat);
    rCockpit.position.set(0, 1.05, -0.4);
    rivalGroup.add(rCockpit);

    const rWing = new THREE.Mesh(wingGeo, wingMat);
    rWing.position.set(0, 1.15, 1.85);
    rivalGroup.add(rWing);

    const rTail = new THREE.Mesh(tailLightStripGeo, redGlowMat);
    rTail.position.set(0, 0.7, 1.98);
    rivalGroup.add(rTail);

    const rLeftTL = new THREE.Mesh(roundTaillightGeo, redGlowMat);
    rLeftTL.position.set(-0.85, 0.65, 1.95);
    rivalGroup.add(rLeftTL);

    const rRightTL = new THREE.Mesh(roundTaillightGeo, redGlowMat);
    rRightTL.position.set(0.85, 0.65, 1.95);
    rivalGroup.add(rRightTL);

    const rUnderglow = new THREE.Mesh(underglowGeo, new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0.4
    }));
    rUnderglow.position.y = 0.08;
    rUnderglow.rotation.x = -Math.PI / 2;
    rivalGroup.add(rUnderglow);

    // Four wheels shared geo/material, positioned locally
    const rw1 = new THREE.Mesh(wheelGeo, tireMat);
    rw1.rotation.z = Math.PI / 2;
    rw1.position.set(-1.05, 0.35, -1.3);
    rivalGroup.add(rw1);
    const rw2 = new THREE.Mesh(wheelGeo, tireMat);
    rw2.rotation.z = Math.PI / 2;
    rw2.position.set(1.05, 0.35, -1.3);
    rivalGroup.add(rw2);
    const rw3 = new THREE.Mesh(wheelGeo, tireMat);
    rw3.rotation.z = Math.PI / 2;
    rw3.position.set(-1.05, 0.35, 1.3);
    rivalGroup.add(rw3);
    const rw4 = new THREE.Mesh(wheelGeo, tireMat);
    rw4.rotation.z = Math.PI / 2;
    rw4.position.set(1.05, 0.35, 1.3);
    rivalGroup.add(rw4);

    scene.add(rivalGroup);
    rivalCarGroups.push(rivalGroup);
  }

  // Return per-frame update function bound to current state s and dt provided externally via closure if needed
  return function(s) {
    // Move player laterally based on steering input offset
    player.position.x = s.x;

    // Update all three rivals: scroll forward relative to player speed
    for (let idx = 0; idx < rivalCarGroups.length; idx++) {
      const rv = rivalCarGroups[idx];
      
      // Relative velocity: target travel ~30 m/s, so relSpeed = baseTarget - actualPlayerSpeed
      const relSpeed = 30 - s.speed;
      
      // Increment Z position by delta over frame time (assuming caller provides dt externally or we approximate here)
      // NOTE: In production, pass dt into this closure. Here we assume simple linear progression for demo purposes.
      // If you want true physics timing, modify signature to `return function(s, dt)`
      
      rv.position.z += 0.5; // placeholder increment; replace with proper integration when available
      
      // Recycle far-ahead cars behind camera threshold z > 10 => wrap around
      if (rv.position.z > 10) {
        rv.position.z -= 80; // loop backward smoothly
      }
    }

    // Pulse underglow intensity based on distance traveled for visual rhythm
    const pulsePhase = Math.sin(s.distance * 0.008) * 0.5 + 0.5;
    underglowPlane.material.opacity = 0.3 + pulsePhase * 0.3;

    // Simple rolling animation on wheels proportional to speed
    const rollAngle = s.speed * 0.015;
    wFL.rotation.x = rollAngle;
    wFR.rotation.x = rollAngle;
    wRL.rotation.x = rollAngle;
    wRR.rotation.x = rollAngle;
  };
}

// End of fleet.js