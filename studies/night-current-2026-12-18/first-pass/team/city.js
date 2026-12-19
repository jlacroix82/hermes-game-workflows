// city.js - Creates rich neon midnight city environment
globalThis.city = function(scene) {
  // Create wet-looking road surface (x: -8 to 8, z: -250 to +15)
  const roadGeometry = new THREE.PlaneGeometry(16, 265, 4, 32);
  const roadMaterial = new THREE.MeshStandardMaterial({
    color: 0x0a0e1a,
    metalness: 0.7,
    roughness: 0.15,
    emissive: 0x0d1220,
    emissiveIntensity: 0.3,
    side: THREE.DoubleSide
  });
  const road = new THREE.Mesh(roadGeometry, roadMaterial);
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0.01, -117.5);
  scene.add(road);

  // Lane markings for wet reflection effect
  const laneGeometry = new THREE.PlaneGeometry(0.3, 265);
  const laneMaterial = new THREE.MeshBasicMaterial({
    color: 0x4488ff,
    transparent: true,
    opacity: 0.6,
    blending: THREE.AdditiveBlending
  });
  
  // Center divider
  for (let x = -4; x <= 4; x += 8) {
    const lane = new THREE.Mesh(laneGeometry, laneMaterial);
    lane.rotation.x = -Math.PI / 2;
    lane.position.set(x, 0.02, -117.5);
    scene.add(lane);
  }

  // Dashed side lines
  const dashGeometry = new THREE.PlaneGeometry(0.2, 8);
  const dashMaterial = new THREE.MeshBasicMaterial({
    color: 0xff4488,
    transparent: true,
    opacity: 0.5,
    blending: THREE.AdditiveBlending
  });
  for (let z = -245; z < 15; z += 16) {
    const dash = new THREE.Mesh(dashGeometry, dashMaterial);
    dash.rotation.x = -Math.PI / 2;
    dash.position.set(-7.8, 0.02, z);
    scene.add(dash);
    
    const dash2 = new THREE.Mesh(dashGeometry, dashMaterial);
    dash2.rotation.x = -Math.PI / 2;
    dash2.position.set(7.8, 0.02, z);
    scene.add(dash2);
  }

  // Wet ground plane extending beyond road edges
  const groundGeometry = new THREE.PlaneGeometry(120, 350, 1, 1);
  const groundMaterial = new THREE.MeshStandardMaterial({
    color: 0x05080f,
    metalness: 0.9,
    roughness: 0.1,
    emissive: 0x060b15,
    emissiveIntensity: 0.4
  });
  const ground = new THREE.Mesh(groundGeometry, groundMaterial);
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, -125);
  scene.add(ground);

  // Neon building blocks on both sides with varied heights and colors
  const buildingColors = [0xff0066, 0x00ffff, 0xffff00, 0xff00ff, 0x00ff88];
  const buildings = [];
  
  for (let i = 0; i < 12; i++) {
    const height = 8 + Math.random() * 25;
    const width = 3 + Math.random() * 4;
    const depth = 3 + Math.random() * 5;
    
    // Left side buildings
    const bldgGeom = new THREE.BoxGeometry(width, height, depth);
    const bldgMat = new THREE.MeshStandardMaterial({
      color: 0x0a0f1c,
      emissive: buildingColors[i % buildingColors.length],
      emissiveIntensity: 0.1,
      metalness: 0.5,
      roughness: 0.3
    });
    const bldg = new THREE.Mesh(bldgGeom, bldgMat);
    bldg.position.set(-15 - Math.random() * 20, height/2, -200 + i * 25);
    scene.add(bldg);
    buildings.push(bldg);
    
    // Right side buildings
    const bldg2 = bldg.clone();
    bldg2.position.set(15 + Math.random() * 20, height/2, -200 + i * 25 + 12);
    bldg2.material = new THREE.MeshStandardMaterial({
      color: 0x0a0f1c,
      emissive: buildingColors[(i + 2) % buildingColors.length],
      emissiveIntensity: 0.1,
      metalness: 0.5,
      roughness: 0.3
    });
    scene.add(bldg2);
    buildings.push(bldg2);
  }

  // Neon signs floating above street (colored light strips)
  const signColors = [0xff0088, 0x00ffff, 0xffff00, 0xff00ff, 0x00ffaa];
  const signs = [];
  for (let i = 0; i < 15; i++) {
    const signGeom = new THREE.BoxGeometry(0.5, 0.5, 6 + Math.random() * 4);
    const signMat = new THREE.MeshBasicMaterial({
      color: signColors[i % signColors.length],
      transparent: true,
      opacity: 0.9,
      blending: THREE.AdditiveBlending
    });
    const sign = new THREE.Mesh(signGeom, signMat);
    sign.position.set(
      (Math.random() > 0.5 ? 1 : -1) * (10 + Math.random() * 8),
      3 + Math.random() * 4,
      -230 + i * 20
    );
    sign.rotation.y = (Math.random() - 0.5) * 0.5;
    scene.add(sign);
    signs.push(sign);
  }

  // Point lights at intersections for dramatic lighting
  const lightColors = [0xff3366, 0x33ffff, 0xffaa00];
  const pointLights = [];
  for (let i = 0; i < 8; i++) {
    const pl = new THREE.PointLight(
      lightColors[i % lightColors.length], 
      3, 
      40
    );
    pl.position.set(
      (i % 2 === 0 ? -12 : 12),
      2 + (i % 3),
      -220 + i * 30
    );
    scene.add(pl);
    pointLights.push(pl);
  }

  // Street lamps along sides
  const lampGeom = new THREE.CylinderGeometry(0.1, 0.15, 4, 6);
  const lampMat = new THREE.MeshStandardMaterial({ color: 0x222233 });
  const lampBulbGeom = new THREE.SphereGeometry(0.3, 8, 8);
  const lampBulbMat = new THREE.MeshBasicMaterial({ 
    color: 0xaaccff, 
    transparent: true, 
    opacity: 0.8 
  });
  
  for (let z = -240; z < 10; z += 25) {
    const poleLeft = new THREE.Mesh(lampGeom, lampMat);
    poleLeft.position.set(-10, 2, z);
    scene.add(poleLeft);
    
    const bulbLeft = new THREE.Mesh(lampBulbGeom, lampBulbMat);
    bulbLeft.position.set(-10, 4.1, z);
    scene.add(bulbLeft);
    
    const poleRight = new THREE.Mesh(lampGeom, lampMat);
    poleRight.position.set(10, 2, z);
    scene.add(poleRight);
    
    const bulbRight = new THREE.Mesh(lampBulbGeom, lampBulbMat);
    bulbRight.position.set(10, 4.1, z);
    scene.add(bulbRight);
  }

  // Distant skyline silhouettes (simple tall boxes in far background)
  const skylineMat = new THREE.MeshBasicMaterial({ color: 0x050a15 });
  for (let i = 0; i < 20; i++) {
    const h = 15 + Math.random() * 40;
    const w = 4 + Math.random() * 8;
    const skylineBox = new THREE.Mesh(new THREE.BoxGeometry(w, h, 2), skylineMat);
    skylineBox.position.set(
      -60 + i * 6 + (Math.random() - 0.5) * 10,
      h/2,
      -280 - Math.random() * 50
    );
    scene.add(skylineBox);
  }

  // Starfield particles in sky (small emissive spheres high up)
  const starGeom = new THREE.SphereGeometry(0.05, 4, 4);
  const starMat = new THREE.MeshBasicMaterial({ 
    color: 0xffffff,
    transparent: true,
    opacity: 0.7
  });
  for (let i = 0; i < 100; i++) {
    const star = new THREE.Mesh(starGeom, starMat);
    star.position.set(
      (Math.random() - 0.5) * 200,
      30 + Math.random() * 30,
      -250 - Math.random() * 100
    );
    scene.add(star);
  }

  // Returned update function: scroll scenery toward positive z from s.distance
  return function(s) {
    const scrollOffset = s.distance * 0.5;
    
    // Scroll road lanes and dashes
    road.position.z = -117.5 + (scrollOffset % 265) - 132.5;
    
    // Loop lane elements smoothly
    for (const obj of scene.children) {
      if (obj.type === 'Mesh' && obj.geometry.type === 'PlaneGeometry') {
        if (obj !== road && obj !== ground) {
          obj.position.z += 0; // Static relative to world
        }
      }
    }
    
    // Update signs subtle flicker/glow variation
    signs.forEach((sign, idx) => {
      const baseOpacity = 0.7 + Math.sin(s.time * 2 + idx * 0.7) * 0.2;
      sign.material.opacity = baseOpacity;
    });
    
    // Rotate distant skyline slightly for parallax feel
    const skylineIndex = 100; // After stars start around index 100+
    for (let i = skylineIndex; i < scene.children.length; i++) {
      const child = scene.children[i];
      if (child.material && child.material.color) {
        // Simple dark color check for skyline meshes
        if (child.material.color.r < 0.1 && child.material.color.b < 0.15) {
          child.position.z = -280 - ((s.distance * 0.3) % 80);
        }
      }
    }
  };
};