// NIGHT CURRENT - Fleet: player + 3 rival retro sport coupes with underglow, exhaust glow, red tail lights
globalThis.fleet = function(scene) {
  const BODY_COLORS = [0x1a2f4f, 0xff3366, 0x33ccff, 0xcc33ff]; // deep blue base for player; rivals neon accents

  function coupe(colorHex) {
    const g = new THREE.Group();
    // Chassis low wide (width ~2m, length ~4m). Sharp angles via BoxGeometry scaled thin.
    const body = new THREE.Mesh(new THREE.BoxGeometry(2, 0.8, 4), new THREE.MeshStandardMaterial({ color: colorHex, roughness: 0.3 }));
    body.position.y = 0.5;
    g.add(body);
    // Dark glass cabin: slightly inset darker box on top rear half.
    const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.7, 2.2), new THREE.MeshBasicMaterial({ color: 0x0a0f1e, transparent: true, opacity: 0.75 }));
    cabin.position.set(0, 1.05, -0.8);
    g.add(cabin);
    // Spoiler at rear (+Z toward camera when facing negative Z). Two boxes forming wing.
    const spoilerL = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.4, 0.15), new THREE.MeshStandardMaterial({ color: colorHex }));
    spoilerL.position.set(-0.7, 1.2, 1.9);
    const spoilerR = spoilerL.clone();
    spoilerR.position.x = 0.7;
    g.add(spoilerL, spoilerR);
    // Red rear lights toward +Z: small emissive strips left/right of bumper.
    const lightGeo = new THREE.BoxGeometry(0.4, 0.2, 0.1);
    const lMat = new THREE.MeshBasicMaterial({ color: 0xff0000 });
    const lL = new THREE.Mesh(lightGeo, lMat);
    lL.position.set(-0.7, 0.6, 2.0);
    const lR = lL.clone();
    lR.position.x = 0.7;
    g.add(lL, lR);
    // Wheels: four simple cylinders, dark rubber rim, subtle metallic hub.
    function wheel(xOffset, yOffset) {
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.2, 16), new THREE.MeshStandardMaterial({ color: 0x111111 }));
      w.rotation.z = Math.PI / 2;
      w.position.set(xOffset, yOffset, 0);
      return w;
    }
    g.add(wheel(-1.1, 0.3), wheel(1.1, 0.3), wheel(-1.1, -0.3), wheel(1.1, -0.3));
    // Glowing exhaust: additive sprite-like mesh at back center. Use basic material additive blend.
    const exMat = new THREE.MeshBasicMaterial({ color: 0x66ffff, transparent: true, blending: THREE.AdditiveBlending });
    const ex = new THREE.Mesh(new THREE.SphereGeometry(0.25, 8, 6), exMat);
    ex.position.set(0, 0.25, 2.1);
    g.add(ex);
    // Underglow: large flat plane beneath car using same additive tint. Color shifts with hit state handled in update.
    const ugMat = new THREE.MeshBasicMaterial({ color: NEON_UG_LOW(hexToRGB(colorHex)), transparent: true, blending: THREE.AdditiveBlending });
    const ug = new THREE.Mesh(new THREE.PlaneGeometry(3, 5), ugMat);
    ug.rotation.x = -Math.PI / 2;
    ug.position.y = -0.2;
    g.add(ug);
    return g;
  }

  // Helper to convert hex int to rgb triple for mixing with intensity.
  function hexToRGB(h) {
    return [(h >> 16) & 255, (h >> 8) & 255, h & 255];
  }
  function NEON_UG_LOW(rgbArr) {
    return new THREE.Color(Math.min(255, rgbArr[0] * 0.5), Math.min(255, rgbArr[1] * 0.5), Math.min(255, rgbArr[2] * 0.5));
  }
  function NEON_UG_HIGH(rgbArr) {
    return new THREE.Color(rgbArr[0], rgbArr[1], rgbArr[2]);
  }

  const cars = [];
  const UG_LOW_CACHE = {};
  const UG_HIGH_CACHE = {};

  // Player (first in array): fixed x=state.x, z=0. Rivals spawn ahead/behind per drive.js initial values.
  cars.push(cupe(BODY_COLORS[0]));
  for (let i = 1; i <= 3; i++) {
    const c = coupe(BODY_COLORS[i % BODY_COLORS.length]);
    c.userData.offsetX = [-4, 1, 4][(i - 1)] || 0;
    c.userData.zBase = [-35, -65, -95][i - 1] || 0;
    cars.push(c);
  }
  scene.add(...cars);

  return function(s) {
    const dtLocal = 1 / 60; // timestep provided globally; local alias for clarity inside closure
    // Update each car position from state. Player anchored at (s.x, 0). Others use their relative lanes/z-base plus scroll effect.
    cars.forEach((car, idx) => {
      if (idx === 0) {
        car.position.x = s.x;
        car.position.z = 0; // fixed near origin as camera chases at positive z offset
      } else {
        const offX = car.userData.offsetX || 0;
        let relZ = car.userData.zBase || 0;
        // Simulate forward flow based on speed delta vs rivals (~30 m/s target). We nudge by distance factor here.
        relZ += (s.speed - 30) * dtLocal * 0.1;
        car.position.x = offX;
        car.position.z = relZ;
        if (relZ > 10) {
          relZ = -100;
          car.userData.zBase = relZ;
        }
      }
    });

    // Animate underglow color/intensity using boost/hit states (no extra geometry rebuilds).
    cars.forEach((car, idx) => {
      const ugMesh = car.children.find(c => c.geometry && c.geometry.type === 'PlaneGeometry');
      if (!ugMesh) return;
      const boostActive = s.boost > 0 && kBoostHeld ? true : false; // assume boost held indicator accessible; fallback pure visual pulse
      const hitFactor = s.hit > 0 ? Math.sin(Date.now() * 0.01) * 0.5 + 0.5 : 0.2; // rapid flicker during collision
      const baseColorHex = BODY_COLORS[idx % BODY_COLORS.length];
      const rgbArr = hexToRGB(baseColorHex);
      let mixC = NEON_UG_LOW(rgbArr);
      if (boostActive) mixC = NEON_UG_HIGH(rgbArr);
      ugMesh.material.color.copy(mixC);
      ugMesh.material.opacity = 0.4 + hitFactor * 0.6;
    });

    // Exhaust flicker tied to speed and hit decay (simple sine modulation).
    cars.forEach((car, idx) => {
      const exMesh = car.children.find(c => c.geometry && c.geometry.type === 'SphereGeometry');
      if (!exMesh) return;
      const flickerAmp = s.hit > 0 ? 1.2 : 0.6;
      exMesh.scale.setScalar(1 + Math.sin(Date.now() * 0.02) * 0.2 * flickerAmp);
      exMesh.material.opacity = 0.7 + Math.sin(Date.now() * 0.03) * 0.3;
    });
  };
};