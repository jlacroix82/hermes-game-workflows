// NIGHT CURRENT - City environment: wet road, neon skyline, scrolling scenery using absolute distance modulo loop
globalThis.city = function(scene) {
  const NEON_COLORS = [0xff3366, 0x33ccff, 0xcc33ff, 0x33ff99];

  // Road surface base (wet-looking via standard material properties)
  const roadGeo = new THREE.PlaneGeometry(16, 275); // z range -250 to +15 (length ~265)
  const roadMat = new THREE.MeshStandardMaterial({ 
    color: 0x1a1f2e, 
    roughness: 0.25, 
    metalness: 0.8,
    emissive: 0x0a0f1e 
  });
  const road = new THREE.Mesh(roadGeo, roadMat);
  road.rotation.x = -Math.PI / 2;
  scene.add(road);

  // Bright cyan/pink edge strips along x=-8..8
  const edgeLeftGeo = new THREE.BoxGeometry(0.4, 0.1, 265);
  const edgeRightGeo = new THREE.BoxGeometry(0.4, 0.1, 265);
  const cyanEdgeMat = new THREE.MeshBasicMaterial({ color: 0x33ccff });
  const pinkEdgeMat = new THREE.MeshBasicMaterial({ color: 0xff3366 });
  
  const edgeL = new THREE.Mesh(edgeLeftGeo, cyanEdgeMat);
  edgeL.position.set(-8, 0.05, -117.5); // centered on -117.5 (mid of -250..+15)
  scene.add(edgeL);
  
  const edgeR = new THREE.Mesh(edgeRightGeo, pinkEdgeMat);
  edgeR.position.set(8, 0.05, -117.5);
  scene.add(edgeR);

  // Lane dashes: periodic vertical boxes across entire length for seamless scroll
  const dashHeight = 10; // spacing between groups
  const totalGroups = Math.floor(265 / dashHeight); // how many groups fit in one block?
  const laneDashes = [];
  for (let i = 0; i < totalGroups * 2; i++) { // two columns (left/right) or single center? Let's do left lane divider and right lane divider
    let colX = (i % 2 === 0) ? -2.6 : 2.6; // approximate lanes at +/-2.6m from center
    
    let groupZStart = -250 + (Math.floor(i/2) * dashHeight);
    
    // Create small dashed segments within this segment
    for (let d = 0; d < 3; d++) {
      let segLen = 1.5;
      let offsetZ = d * 3.0;
      
      let dashGeo = new THREE.BoxGeometry(0.2, 0.05, segLen);
      let dash = new THREE.Mesh(dashGeo, new THREE.MeshBasicMaterial({ color: 0xffffff }));
      dash.position.set(colX, 0.05, groupZStart + offsetZ);
      scene.add(dash);
      
      laneDashes.push({ mesh: dash, baseZ: groupZStart + offsetZ });
    }
  }

  // Skyline towers with illuminated windows - procedural boxes
  function addTower(x, zOffset, height, hueIndex) {
    const t = new THREE.Group();
    
    // Tower body
    const body = new THREE.Mesh(
      new THREE.BoxGeometry(2, height, 2), 
      new THREE.MeshStandardMaterial({ color: 0x111822 })
    );
    body.position.y = height / 2;
    t.add(body);
    
    // Horizontal window strips (emissive planes on face)
    const windowCount = Math.floor(height / 12);
    for (let w = 0; w < windowCount; w++) {
      let winY = 10 + w * 12;
      let stripGeo = new THREE.PlaneGeometry(1.8, 2);
      let stripMat = new THREE.MeshBasicMaterial({ 
        color: NEON_COLORS[hueIndex], 
        transparent: true, 
        opacity: 0.9 
      });
      let strip = new THREE.Mesh(stripGeo, stripMat);
      strip.position.set(1.1, winY, 0);
      strip.rotation.y = Math.PI / 2;
      t.add(strip);
      
      let stripBack = strip.clone();
      stripBack.position.z = 0.01;
      stripBack.position.x = -1.1;
      t.add(stripBack);
    }
    
    // Neon side stripe accent
    const strip = new THREE.Mesh(new THREE.BoxGeometry(0.3, height * 0.7, 0.1), new THREE.MeshBasicMaterial({ color: NEON_COLORS[(hueIndex+1)%NEON_COLORS.length] }));
    strip.position.set(1.0, height * 0.5, 1.0);
    t.add(strip);
    
    return t;
  }

  // Create repeating city blocks behind player far away
  const skylineBlocks = [];
  const blockLength = 40; // each block covers 40 meters in Z direction
  const numBlocks = 8; // enough to cover large background area
  
  for (let b = 0; b < numBlocks; b++) {
    let baseZ = -250 + (b * blockLength);
    if (baseZ > 15) continue; // only build up to visible start point
    
    const bgGroup = new THREE.Group();
    
    // Add multiple towers per block for density
    const towerCount = 4 + Math.floor(Math.random() * 3);
    for (let tc = 0; tc < towerCount; tc++) {
      let tx = -80 + (tc * 16) + (Math.random() * 4); // spread across wide X
      let h = 50 + Math.random() * 120;
      let tz = baseZ + (Math.random() * blockLength);
      
      if (tz < -250 || tz > 15) continue; // safety check
      
      const t = addTower(tx, tz, h, Math.floor(Math.random() * NEON_COLORS.length));
      t.position.set(tx, 0, tz);
      bgGroup.add(t);
    }
    
    scene.add(bgGroup);
    skylineBlocks.push(bgGroup);
  }

  // Starfield Points above horizon only
  const starCount = 500;
  const positions = new Float32Array(starCount * 3);
  for (let i = 0; i < starCount; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 250;
    positions[i * 3 + 1] = 80 + Math.random() * 80;
    positions[i * 3 + 2] = -350 - Math.random() * 100;
  }
  const stars = new THREE.Points(
    new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(positions, 3)),
    new THREE.PointsMaterial({ color: 0xffffff, size: 0.3 })
  );
  scene.add(stars);

  // Scrolling update using s.distance modulo repeated blocks
  // This creates seamless infinite loop by shifting elements forward when they pass +15
  return function(s) {
    // Shift all skyline blocks forward based on absolute distance modulo cycle length
    // Each group remains static position-wise, we wrap individual children (towers) inside them
    skylineBlocks.forEach((block) => {
      if (!block.userData.initialZSet) {
        block.children.forEach(child => {
          child.userData.initialZ = child.position.z;
        });
        block.userData.initialZSet = true;
      }
      
      const initialZs = block.children.map(child => child.userData.initialZ);
      for (let i = 0; i < block.children.length; i++) {
        const tower = block.children[i];
        const initialZ = initialZs[i];
        
        // Use the exact formula provided: z = 15 - (((15 - initialZ - s.distance) % 265 + 265) % 265)
        let wrappedZ = 15 - (((15 - initialZ - s.distance) % 265 + 265) % 265);
        tower.position.z = wrappedZ;
      }
    });
    
    // Scroll lane dashes similarly for smooth flow using stored initial positions and modulo
    laneDashes.forEach((dashObj) => {
      // Save initial z once via userData if not already done
      if (dashObj.mesh.userData.initialZ === undefined) {
        dashObj.mesh.userData.initialZ = dashObj.mesh.position.z;
      }
      
      const initialZ = dashObj.mesh.userData.initialZ;
      // Same wrapping as towers: z = 15 - (((15 - initialZ - s.distance) % 265 + 265) % 265)
      let wrappedZ = 15 - (((15 - initialZ - s.distance) % 265 + 265) % 265);
      dashObj.mesh.position.z = wrappedZ;
    });
  };
};