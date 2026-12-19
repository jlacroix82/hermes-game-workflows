// NIGHT CURRENT - Fleet: Player + 3 rival retro sports coupes with underglow, exhaust, red tail lights
globalThis.fleet = function(scene) {
  const BODY_COLORS = [0x1a2f4f, 0xff3366, 0x33ccff, 0xcc33ff]; // deep blue base player; neon rivals

  function coupe(colorHex) {
    const g = new THREE.Group();
    
    // Chassis low wide (width ~2m, length ~4m)
    const body = new THREE.Mesh(
      new THREE.BoxGeometry(2, 0.8, 4), 
      new THREE.MeshStandardMaterial({ color: colorHex })
    );
    body.position.y = 0.5;
    g.add(body);
    
    // Dark glass cabin inset on top rear half
    const cabin = new THREE.Mesh(
      new THREE.BoxGeometry(1.6, 0.7, 2.2), 
      new THREE.MeshBasicMaterial({ color: 0x0a0f1e, transparent: true, opacity: 0.75 })
    );
    cabin.position.set(0, 1.05, -0.8);
    g.add(cabin);
    
    // Spoiler wing at rear (+Z toward camera)
    const spoilerL = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.4, 0.15), new THREE.MeshStandardMaterial({ color: colorHex }));
    spoilerL.position.set(-0.7, 1.2, 1.9);
    const spoilerR = spoilerL.clone();
    spoilerR.position.x = 0.7;
    g.add(spoilerL, spoilerR);
    
    // Red rear lights toward +Z
    const lightGeo = new THREE.BoxGeometry(0.4, 0.2, 0.1);
    const lMat = new THREE.MeshBasicMaterial({ color: 0xff0000 });
    const lL = new THREE.Mesh(lightGeo, lMat);
    lL.position.set(-0.7, 0.6, 2.0);
    const lR = lL.clone();
    lR.position.x = 0.7;
    g.add(lL, lR);
    
    // Wheels: four simple cylinders dark rubber rim metallic hub
    function wheel(xOffset, yOffset, zOffset) {
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.2, 16), new THREE.MeshStandardMaterial({ color: 0x111111 }));
      w.rotation.z = Math.PI / 2;
      w.position.set(xOffset, yOffset, zOffset);
      return w;
    }
    // Place wheels in corners of car footprint
    const FL_wheel = wheel(-1.0, 0.3, -1.8);
    const FR_wheel = wheel(1.0, 0.3, -1.8);
    const RL_wheel = wheel(-1.0, 0.3, 1.8);
    const RR_wheel = wheel(1.0, 0.3, 1.8);
    g.add(FL_wheel, FR_wheel, RL_wheel, RR_wheel);
    
    // Glowing exhaust: additive mesh at back center
    const exMat = new THREE.MeshBasicMaterial({ 
      color: 0x66ffff, 
      transparent: true, 
      blending: THREE.AdditiveBlending 
    });
    const ex = new THREE.Mesh(new THREE.SphereGeometry(0.25, 8, 6), exMat);
    ex.position.set(0, 0.25, 2.1);
    g.add(ex);
    
    // Underglow plane beneath car using same additive tint
    const rgbArr = new THREE.Color(colorHex).toArray().map(v => v * 255);
    const ugColorBase = new THREE.Color(Math.min(rgbArr[0]*0.6, 1), Math.min(rgbArr[1]*0.6, 1), Math.min(rgbArr[2]*0.6, 1));
    
    const ugMat = new THREE.MeshBasicMaterial({ 
      color: ugColorBase, 
      transparent: true, 
      opacity: 0.5,
      blending: THREE.AdditiveBlending 
    });
    const ug = new THREE.Mesh(new THREE.PlaneGeometry(3, 5), ugMat);
    ug.rotation.x = -Math.PI / 2;
    ug.position.y = -0.2;
    g.add(ug);
    
    return g;
  }

  const cars = [];
  
  // Player fixed x=s.x z=0 first in array
  cars.push(coupe(BODY_COLORS[0]));
  
  // Rivals spawn ahead/behind per drive.js initial values
  for (let i = 1; i <= 3; i++) {
    let c = coupe(BODY_COLORS[i % BODY_COLORS.length]);
    c.userData.offsetX = [-4, 1, 4][(i-1)] || 0;
    c.userData.zBase = [-35, -65, -95][i-1] || 0;
    cars.push(c);
  }
  
  scene.add(...cars);
  
  return function(s) {
    const dtLocal = 1 / 60;
    
    // Update each car position based on state variables
    cars.forEach((car, idx) => {
      if (idx === 0) {
        // Player anchored at (s.x, 0)
        car.position.x = s.x;
        car.position.z = 0;
      } else {
        // Direct use of rival state from s.rivals[i-1] for ith car (idx > 0)
        const rIdx = idx - 1;
        car.position.x = s.rivals[rIdx].x;
        car.position.z = s.rivals[rIdx].z;
      }
      
      // Animate underglow and exhaust flicker based on boost/hit states
      // Find planes/spheres by geometry type
      const ugMesh = car.children.find(c => c.geometry && c.geometry.type === 'PlaneGeometry');
      if (!ugMesh) return;
      
      const hitFactor = s.hit > 0 ? (Date.now() * 0.01 % 1) : 0; // rapid pulse during collision
      const baseColorHex = BODY_COLORS[idx % BODY_COLORS.length];
      const rgbArr = new THREE.Color(baseColorHex).toArray().map(v => v * 255);
      
      let ugIntensity = 0.6;
      if (idx === 0 && s.boost >= 0.8) { // assume high boost indicator for player
        ugIntensity = 1.0;
      } else if (hitFactor > 0.5) {
        ugIntensity = 0.9;
      }
      
      const currentUGColor = new THREE.Color(
        Math.min(rgbArr[0] * ugIntensity, 1),
        Math.min(rgbArr[1] * ugIntensity, 1),
        Math.min(rgbArr[2] * ugIntensity, 1)
      );
      ugMesh.material.color.copy(currentUGColor);
      ugMesh.material.opacity = 0.4 + (hitFactor * 0.4);
      
      // Exhaust flicker tied to speed and hit decay
      const exMesh = car.children.find(c => c.geometry && c.geometry.type === 'SphereGeometry');
      if (exMesh) {
        const flickerAmp = s.hit > 0 ? 1.2 : 0.6;
        const scalePulse = 1 + Math.sin(Date.now() * 0.02) * 0.2 * flickerAmp;
        exMesh.scale.setScalar(scalePulse);
        exMesh.material.opacity = 0.7 + Math.sin(Date.now() * 0.03) * 0.3;
      }
    });
  };
};