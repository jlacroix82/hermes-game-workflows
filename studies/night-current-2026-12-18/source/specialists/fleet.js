// fleet.js - NIGHT CURRENT Fleet Specialist Module (r170)
function fleet(scene) {
  const player = new THREE.Group();
  
  // Chassis: low wide body 2x4
  const chassisGeo = new THREE.BoxGeometry(2, 0.3, 4);
  const chassisMat = new THREE.MeshStandardMaterial({color: 0xff2a6d, metalness:0.8, roughness:0.3});
  const chassis = new THREE.Mesh(chassisGeo, chassisMat);
  chassis.position.y = 0.5;
  player.add(chassis);

  // Cockpit: dark glass cabin
  const cockpitGeo = new THREE.BoxGeometry(1.4, 0.5, 1.8);
  const cockpitMat = new THREE.MeshPhongMaterial({color:0x0a0a14, transparent:true, opacity:0.7});
  const cockpit = new THREE.Mesh(cockpitGeo, cockpitMat);
  cockpit.position.set(0, 0.9, -0.6);
  player.add(cockpit);

  // Spoiler wing raised at back
  const wingGeo = new THREE.BoxGeometry(1.6, 0.08, 0.35);
  const wingMat = new THREE.MeshPhongMaterial({color:0x202030});
  const wingL = new THREE.Mesh(wingGeo, wingMat.clone());
  wingL.position.set(-0.75, 1.0, 1.95);
  wingL.rotation.x = Math.PI * 0.05;
  player.add(wingL);
  
  const wingR = new THREE.Mesh(wingGeo, wingMat);
  wingR.position.set(0.75, 1.0, 1.95);
  wingR.rotation.x = Math.PI * 0.05;
  player.add(wingR);

  // Support pillars connecting spoiler
  const pillarGeo = new THREE.CylinderGeometry(0.04, 0.04, 0.25);
  const pillarMat = new THREE.MeshPhongMaterial({color:0x202030});
  const pl = new THREE.Mesh(pillarGeo, pillarMat);
  pl.position.set(-0.75, 0.9, 1.95);
  player.add(pl);
  const pr = new THREE.Mesh(pillarGeo, pillarMat);
  pr.position.set(0.75, 0.9, 1.95);
  player.add(pr);

  // Red tail light strip
  const lightStripGeo = new THREE.BoxGeometry(1.8, 0.08, 0.06);
  const lightStripMat = new THREE.MeshBasicMaterial({color:0xff0000});
  const tailLight = new THREE.Mesh(lightStripGeo, lightStripMat);
  tailLight.position.set(0, 0.6, 1.98);
  player.add(tailLight);

  // Round taillights on each side
  const roundLightGeo = new THREE.SphereGeometry(0.12);
  const leftRound = new THREE.Mesh(roundLightGeo, lightStripMat.clone());
  leftRound.position.set(-0.8, 0.5, 1.96);
  player.add(leftRound);
  const rightRound = new THREE.Mesh(roundLightGeo, lightStripMat);
  rightRound.position.set(0.8, 0.5, 1.96);
  player.add(rightRound);

  // Glowing exhaust pipes at bottom back
  const exhaustGeo = new THREE.ConeGeometry(0.06, 0.2, 6);
  const glowExhaust = new THREE.MeshBasicMaterial({color:0x00ffff});
  const exL = new THREE.Mesh(exhaustGeo, glowExhaust);
  exL.position.set(-0.4, 0.35, 1.85);
  exL.rotation.x = -Math.PI * 0.25;
  player.add(exL);
  const exR = new THREE.Mesh(exhaustGeo, glowExhaust);
  exR.position.set(0.4, 0.35, 1.85);
  exR.rotation.x = -Math.PI * 0.25;
  player.add(exR);

  // Underglow: flat emissive plane beneath chassis
  const glowGeo = new THREE.PlaneGeometry(2.2, 4.4);
  const glowUnder = new THREE.Mesh(glowGeo, new THREE.MeshBasicMaterial({
    color: 0xff1493, 
    transparent: true, 
    opacity: 0.6
  }));
  glowUnder.position.y = 0.05;
  player.add(glowUnder);

  // Wheels - four cylinders
  const wheelGeo = new THREE.CylinderGeometry(0.35, 0.35, 0.25, 8);
  const wheelMat = new THREE.MeshPhongMaterial({color:0x101018});
  const wFL = new THREE.Mesh(wheelGeo, wheelMat);
  wFL.position.set(-1.05, 0.35, -1.5);
  player.add(wFL);
  const wFR = new THREE.Mesh(wheelGeo, wheelMat);
  wFR.position.set(1.05, 0.35, -1.5);
  player.add(wFR);
  const wRL = new THREE.Mesh(wheelGeo, wheelMat);
  wRL.position.set(-1.05, 0.35, 1.5);
  player.add(wRL);
  const wRR = new THREE.Mesh(wheelGeo, wheelMat);
  wRR.position.set(1.05, 0.35, 1.5);
  player.add(wRR);

  scene.add(player);

  // Rivals setup - 3 different colors
  const rivalColors = [0x3a86ff, 0xfb5607, 0xb5e28f];
  const rivals = [];
  for(let i=0;i<3;i++) {
    const rivalGroup = new THREE.Group();
    
    const rChassis = new THREE.Mesh(chassisGeo, new THREE.MeshStandardMaterial({
      color: rivalColors[i], metalness: 0.8, roughness: 0.3
    }));
    rChassis.position.y = 0.5;
    rivalGroup.add(rChassis);

    const rCockpit = new THREE.Mesh(cockpitGeo, cockpitMat);
    rCockpit.position.set(0, 0.9, -0.6);
    rivalGroup.add(rCockpit);

    const rWing = new THREE.Mesh(wingGeo, wingMat.clone());
    rWing.position.set(0, 1.0, 1.95);
    rWing.rotation.x = Math.PI * 0.05;
    rivalGroup.add(rWing);

    const rTail = new THREE.Mesh(lightStripGeo, lightStripMat);
    rTail.position.set(0, 0.6, 1.98);
    rivalGroup.add(rTail);

    const rGlow = new THREE.Mesh(glowGeo, new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent:true, opacity: 0.4
    }));
    rGlow.position.y = 0.05;
    rivalGroup.add(rGlow);

    const rw1 = new THREE.Mesh(wheelGeo, wheelMat);
    rw1.position.set(-1.05, 0.35, -1.5);
    rivalGroup.add(rw1);
    const rw2 = new THREE.Mesh(wheelGeo, wheelMat);
    rw2.position.set(1.05, 0.35, -1.5);
    rivalGroup.add(rw2);
    const rw3 = new THREE.Mesh(wheelGeo, wheelMat);
    rw3.position.set(-1.05, 0.35, 1.5);
    rivalGroup.add(rw3);
    const rw4 = new THREE.Mesh(wheelGeo, wheelMat);
    rw4.position.set(1.05, 0.35, 1.5);
    rivalGroup.add(rw4);

    scene.add(rivalGroup);
    rivals.push(rivalGroup);
  }

  // Update function: returns per-frame updater using state s
  return function(s) {
    // Move player based on steering input x offset from centerline
    player.position.x = s.x;

    // Animate rivals scrolling forward toward camera (z increases)
    for(let i=0;i<rivals.length;i++) {
      rivals[i].position.set(s.rivals[i].x,0,s.rivals[i].z);
    }

    // Pulse the underglow with distance traveled
    const pulse = 0.5 + 0.3 * Math.sin(s.distance * 0.01);
    glowUnder.material.opacity = pulse;

    // Rotate wheels slightly for rolling effect
    const wheelAngle = s.speed * 0.02;
    wFL.rotation.z = wheelAngle;
    wFR.rotation.z = wheelAngle;
    wRL.rotation.z = wheelAngle;
    wRR.rotation.z = wheelAngle;
  };
}
