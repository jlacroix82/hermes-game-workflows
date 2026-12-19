// NIGHT CURRENT - City environment: wet road, neon skyline, scrolling scenery
globalThis.city = function(scene) {
  const WET = 0x1a1f2e; // Dark navy base
  const NEON_COLORS = [0xff3366, 0x33ccff, 0xcc33ff, 0x33ff99];

  // Road surface: straight x=-8..+8, y=0 (player at z=0). Wet sheen via emissive planes + mirrored highlights.
  const roadGeo = new THREE.PlaneGeometry(16, 400);
  const roadMat = new THREE.MeshStandardMaterial({ color: WET, roughness: 0.25, metalness: 0.7, emissive: 0x0a0f1e });
  const road = new THREE.Mesh(roadGeo, roadMat);
  road.rotation.x = -Math.PI / 2;
  scene.add(road);

  // Lanes: subtle white dashes down center for readability.
  for (let i = -10; i <= 10; i++) {
    if (i % 4 !== 0) continue; // sparse spacing
    const dash = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.05, 4), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    dash.position.set(i * 0.8, 0.05, -50 + Math.random() * 300);
    scene.add(dash);
  }

  // Skyline towers: procedural boxes with emissive colored strips + starry sky above.
  function tower(x, z, height, hueIndex) {
    const t = new THREE.Group();
    const body = new THREE.Mesh(new THREE.BoxGeometry(2, height, 2), new THREE.MeshStandardMaterial({ color: 0x111822, roughness: 0.8 }));
    body.position.y = height / 2;
    t.add(body);
    // Neon strip on one side (mirrored light effect).
    const strip = new THREE.Mesh(new THREE.BoxGeometry(0.3, height * 0.6, 0.1), new THREE.MeshBasicMaterial({ color: NEON_COLORS[hueIndex] }));
    strip.position.set(1.0, height * 0.5, 0);
    t.add(strip);
    return t;
  }

  // Large distinct skyline behind player (far z negative), stars as points.
  const skylineGroup = new THREE.Group();
  for (let i = 0; i < 20; i++) {
    const x = (Math.random() - 0.5) * 200;
    const h = 40 + Math.random() * 120;
    const hue = i % NEON_COLORS.length;
    skylineGroup.add(tower(x, -250, h, hue));
  }
  scene.add(skylineGroup);

  // Starfield: Points above horizon only.
  const starCount = 500;
  const positions = new Float32Array(starCount * 3);
  for (let i = 0; i < starCount; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 200;   // wide spread across sky
    positions[i * 3 + 1] = 80 + Math.random() * 60;     // high up
    positions[i * 3 + 2] = -300 - Math.random() * 100;  // far back
  }
  const stars = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(positions, 3)), new THREE.PointsMaterial({ color: 0xffffff, size: 0.3 }));
  scene.add(stars);

  // Scrolling update function driven by distance (positive z direction toward camera).
  return function(s) {
    // Move road slightly forward to simulate speed feel without rebuilding geometry per frame.
    road.position.z += s.speed * dt * 0.01; // gentle creep; main motion from rivals/camera

    // Scroll skyline and lane markers based on distance delta.
    skylineGroup.position.z += s.distance * 0.005;
    if (skylineGroup.position.z > 100) skylineGroup.position.z -= 200; // loop seamlessly over large range

    // Dashers loop naturally due to random placement across wide z-range.
    scene.children.forEach(child => {
      if (child.geometry && child.geometry.type === 'BoxGeometry' && child.position.y === 0.05) {
        child.position.z += s.speed * dt * 0.01;
        if (child.position.z > 150) child.position.z = -250;
      }
    });

    // Mirror glow under vehicles handled in fleet.js using additive sprites/meshes tied to s.hit state.
  };
};