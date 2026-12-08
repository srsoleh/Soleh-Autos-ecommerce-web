/**
 * SOLEH AUTOS — Compact Slow Roads Low-Poly 3D Car Animation
 * Borderless studio integration, scroll-reactive & cursor-reactive.
 */
(function () {
  function buildSlowRoadsCar() {
    const car = new THREE.Group();

    const paintMat = new THREE.MeshStandardMaterial({
      color: 0xe63946,
      roughness: 0.52,
      metalness: 0.16,
      flatShading: true,
    });

    const trimMat = new THREE.MeshStandardMaterial({
      color: 0x1e2430,
      roughness: 0.78,
      metalness: 0.1,
      flatShading: true,
    });

    const tireMat = new THREE.MeshStandardMaterial({
      color: 0x12151c,
      roughness: 0.88,
      metalness: 0.05,
      flatShading: true,
    });

    const rimMat = new THREE.MeshStandardMaterial({
      color: 0xd1d5db,
      roughness: 0.35,
      metalness: 0.55,
      flatShading: true,
    });

    const glassMat = new THREE.MeshStandardMaterial({
      color: 0x141b26,
      roughness: 0.2,
      metalness: 0.38,
      flatShading: true,
    });

    const headlightMat = new THREE.MeshBasicMaterial({ color: 0xfef3c7 });
    const taillightMat = new THREE.MeshBasicMaterial({ color: 0xff3b3b });
    const plateMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc });

    // Lower body chassis
    const lowerShape = new THREE.Shape();
    lowerShape.moveTo(-2.18, 0.24);
    lowerShape.lineTo(-2.22, 0.54);
    lowerShape.lineTo(-2.05, 0.72);
    lowerShape.lineTo(-1.02, 0.82);
    lowerShape.lineTo(1.25, 0.86);
    lowerShape.lineTo(2.12, 0.82);
    lowerShape.lineTo(2.2, 0.48);
    lowerShape.lineTo(2.08, 0.24);
    lowerShape.closePath();

    const lowerGeo = new THREE.ExtrudeGeometry(lowerShape, {
      steps: 1,
      depth: 1.66,
      bevelEnabled: true,
      bevelThickness: 0.07,
      bevelSize: 0.04,
      bevelSegments: 1,
    });
    lowerGeo.translate(0, 0, -0.83);
    const lowerMesh = new THREE.Mesh(lowerGeo, paintMat);
    lowerMesh.castShadow = true;
    lowerMesh.receiveShadow = true;
    car.add(lowerMesh);

    // Upper cabin
    const cabinShape = new THREE.Shape();
    cabinShape.moveTo(-1.04, 0.8);
    cabinShape.lineTo(-0.42, 1.32);
    cabinShape.lineTo(0.74, 1.32);
    cabinShape.lineTo(1.62, 0.84);
    cabinShape.closePath();

    const cabinGeo = new THREE.ExtrudeGeometry(cabinShape, {
      steps: 1,
      depth: 1.38,
      bevelEnabled: true,
      bevelThickness: 0.04,
      bevelSize: 0.03,
      bevelSegments: 1,
    });
    cabinGeo.translate(0, 0, -0.69);
    const cabinMesh = new THREE.Mesh(cabinGeo, paintMat);
    cabinMesh.castShadow = true;
    car.add(cabinMesh);

    // Low-poly dark window blocks
    const frontGlass = new THREE.Mesh(
      new THREE.BoxGeometry(0.76, 0.44, 1.24),
      glassMat
    );
    frontGlass.position.set(-0.7, 1.07, 0);
    frontGlass.rotation.z = -0.68;
    car.add(frontGlass);

    const rearGlass = new THREE.Mesh(
      new THREE.BoxGeometry(0.96, 0.42, 1.22),
      glassMat
    );
    rearGlass.position.set(1.16, 1.08, 0);
    rearGlass.rotation.z = 0.48;
    car.add(rearGlass);

    [-0.725, 0.725].forEach((zPos) => {
      const sideWindow = new THREE.Mesh(
        new THREE.BoxGeometry(1.42, 0.36, 0.04),
        glassMat
      );
      sideWindow.position.set(0.18, 1.05, zPos);
      car.add(sideWindow);
    });

    // Lower trim, wheel arches, spoiler & mirrors
    const skirt = new THREE.Mesh(
      new THREE.BoxGeometry(4.46, 0.16, 1.78),
      trimMat
    );
    skirt.position.set(0, 0.25, 0);
    skirt.castShadow = true;
    car.add(skirt);

    [-1.32, 1.32].forEach((xPos) => {
      [-0.86, 0.86].forEach((zPos) => {
        const arch = new THREE.Mesh(
          new THREE.BoxGeometry(0.92, 0.26, 0.14),
          trimMat
        );
        arch.position.set(xPos, 0.45, zPos);
        car.add(arch);
      });
    });

    const spoiler = new THREE.Mesh(
      new THREE.BoxGeometry(0.22, 0.06, 1.54),
      trimMat
    );
    spoiler.position.set(2.04, 0.9, 0);
    spoiler.rotation.z = -0.18;
    car.add(spoiler);

    [-0.86, 0.86].forEach((zPos) => {
      const mirror = new THREE.Mesh(
        new THREE.BoxGeometry(0.16, 0.1, 0.2),
        paintMat
      );
      mirror.position.set(-0.78, 0.9, zPos);
      car.add(mirror);
    });

    // Grille, headlights, taillights, plate, exhausts
    const grille = new THREE.Mesh(
      new THREE.BoxGeometry(0.08, 0.2, 0.96),
      trimMat
    );
    grille.position.set(-2.23, 0.44, 0);
    car.add(grille);

    [-0.64, 0.64].forEach((zPos) => {
      const lamp = new THREE.Mesh(
        new THREE.BoxGeometry(0.08, 0.13, 0.34),
        headlightMat
      );
      lamp.position.set(-2.22, 0.56, zPos);
      car.add(lamp);

      const tail = new THREE.Mesh(
        new THREE.BoxGeometry(0.08, 0.13, 0.38),
        taillightMat
      );
      tail.position.set(2.21, 0.66, zPos);
      car.add(tail);
    });

    const rearPlate = new THREE.Mesh(
      new THREE.BoxGeometry(0.05, 0.14, 0.42),
      plateMat
    );
    rearPlate.position.set(2.22, 0.46, 0);
    car.add(rearPlate);

    [-0.52, 0.52].forEach((zPos) => {
      const pipe = new THREE.Mesh(
        new THREE.CylinderGeometry(0.055, 0.055, 0.14, 8),
        rimMat
      );
      pipe.rotation.z = Math.PI / 2;
      pipe.position.set(2.23, 0.23, zPos);
      car.add(pipe);
    });

    // 4 Faceted low-poly wheels
    const spinWheels = [];
    const frontPivots = [];
    const wheelConfigs = [
      { pos: [-1.32, 0.36, 0.86], front: true },
      { pos: [-1.32, 0.36, -0.86], front: true },
      { pos: [1.32, 0.36, 0.86], front: false },
      { pos: [1.32, 0.36, -0.86], front: false },
    ];

    const tireGeo = new THREE.CylinderGeometry(0.36, 0.36, 0.26, 12);
    tireGeo.rotateX(Math.PI / 2);
    const rimGeo = new THREE.CylinderGeometry(0.21, 0.21, 0.275, 10);
    rimGeo.rotateX(Math.PI / 2);
    const capGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.29, 8);
    capGeo.rotateX(Math.PI / 2);

    wheelConfigs.forEach(({ pos, front }) => {
      const steerPivot = new THREE.Group();
      steerPivot.position.set(pos[0], pos[1], pos[2]);

      const spinGroup = new THREE.Group();
      const tire = new THREE.Mesh(tireGeo, tireMat);
      tire.castShadow = true;
      spinGroup.add(tire);
      spinGroup.add(new THREE.Mesh(rimGeo, rimMat));
      spinGroup.add(new THREE.Mesh(capGeo, trimMat));

      const cross = new THREE.Mesh(
        new THREE.BoxGeometry(0.36, 0.05, 0.285),
        trimMat
      );
      spinGroup.add(cross);

      steerPivot.add(spinGroup);
      car.add(steerPivot);
      spinWheels.push(spinGroup);
      if (front) frontPivots.push(steerPivot);
    });

    const beam = new THREE.SpotLight(0xfef3c7, 1.8, 12, Math.PI / 4.5, 0.65, 1.3);
    beam.position.set(-2.2, 0.6, 0);
    beam.target.position.set(-8, 0, 0);
    car.add(beam);
    car.add(beam.target);

    // Compact scale for refined hero & dashboard proportions
    car.scale.setScalar(0.68);

    return { car, spinWheels, frontPivots };
  }

  window.initScroll3DShowroom = function (containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container || typeof THREE === "undefined") return;

    const heightClass = options.heightClass || "h-[260px] sm:h-[320px]";
    container.innerHTML = `<div id="${containerId}-stage" class="w-full ${heightClass}"></div>`;
    const stage = document.getElementById(`${containerId}-stage`);

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x131720, 0.068);

    const width = stage.clientWidth || 640;
    const height = stage.clientHeight || 300;

    const camera = new THREE.PerspectiveCamera(35, width / height, 0.1, 100);
    camera.position.set(-5.8, 2.0, 5.2);

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: "high-performance",
    });
    renderer.setClearColor(0x131720, 0);
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    stage.appendChild(renderer.domElement);

    // Studio lighting matched to #131720 / #e63946 palette
    scene.add(new THREE.HemisphereLight(0xf8fafc, 0x1e2430, 1.1));

    const sunLight = new THREE.DirectionalLight(0xfffbeb, 1.9);
    sunLight.position.set(-5, 9, 6);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.set(1024, 1024);
    scene.add(sunLight);

    const rimLight = new THREE.DirectionalLight(0xfca5a5, 0.7);
    rimLight.position.set(6, 4, -5);
    scene.add(rimLight);

    // Compact Slow Roads ribbon road scaled to the 0.68x car
    const shadowFloor = new THREE.Mesh(
      new THREE.PlaneGeometry(50, 50),
      new THREE.ShadowMaterial({ opacity: 0.36 })
    );
    shadowFloor.rotation.x = -Math.PI / 2;
    shadowFloor.receiveShadow = true;
    scene.add(shadowFloor);

    const roadRibbon = new THREE.Mesh(
      new THREE.PlaneGeometry(26, 2.8),
      new THREE.MeshStandardMaterial({
        color: 0x1d2330,
        roughness: 0.9,
        metalness: 0.06,
        flatShading: true,
      })
    );
    roadRibbon.rotation.x = -Math.PI / 2;
    roadRibbon.position.y = 0.004;
    roadRibbon.receiveShadow = true;
    scene.add(roadRibbon);

    const edgeMat = new THREE.MeshBasicMaterial({
      color: 0x64748b,
      transparent: true,
      opacity: 0.45,
    });
    [-1.32, 1.32].forEach((z) => {
      const line = new THREE.Mesh(new THREE.BoxGeometry(26, 0.006, 0.045), edgeMat);
      line.position.set(0, 0.008, z);
      scene.add(line);
    });

    const dashMat = new THREE.MeshBasicMaterial({
      color: 0xfef3c7,
      transparent: true,
      opacity: 0.7,
    });
    const markers = [];
    for (let i = -6; i <= 6; i++) {
      const dash = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.008, 0.06), dashMat);
      dash.position.set(i * 2.0, 0.01, 0);
      scene.add(dash);
      markers.push(dash);
    }

    const model = buildSlowRoadsCar();
    scene.add(model.car);

    let targetCursorX = 0;
    let targetCursorY = 0;
    let smoothCursorX = 0;
    let smoothCursorY = 0;
    let cursorActive = false;

    let lastScrollY = window.scrollY || 0;
    let scrollVelocity = 0;
    let targetScrollRatio = 0;
    let smoothScrollRatio = 0;
    let roadOffset = 0;
    let wheelAngle = 0;

    stage.addEventListener("pointermove", (e) => {
      const rect = stage.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      targetCursorX = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      targetCursorY = ((e.clientY - rect.top) / rect.height) * 2 - 1;
      cursorActive = true;
    });

    stage.addEventListener("pointerleave", () => {
      cursorActive = false;
      targetCursorX = 0;
      targetCursorY = 0;
    });

    function updateScrollTargets() {
      const y = window.scrollY || 0;
      const maxScroll = Math.max(
        1,
        document.documentElement.scrollHeight - window.innerHeight
      );
      const delta = y - lastScrollY;
      lastScrollY = y;
      scrollVelocity += delta * 0.011;
      targetScrollRatio = Math.min(1, Math.max(0, y / maxScroll));
    }

    window.addEventListener("scroll", updateScrollTargets, { passive: true });
    updateScrollTargets();

    const resizeObserver = new ResizeObserver(() => {
      const w = stage.clientWidth;
      const h = stage.clientHeight;
      if (w > 0 && h > 0) {
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
      }
    });
    resizeObserver.observe(stage);

    let clock = 0;
    function animate() {
      requestAnimationFrame(animate);
      clock += 0.016;

      smoothCursorX += (targetCursorX - smoothCursorX) * 0.07;
      smoothCursorY += (targetCursorY - smoothCursorY) * 0.07;
      smoothScrollRatio += (targetScrollRatio - smoothScrollRatio) * 0.08;
      scrollVelocity *= 0.92;

      const driveSpeed = 0.028 + scrollVelocity;
      roadOffset += driveSpeed * 1.15;

      markers.forEach((m, idx) => {
        let x = ((idx - 6) * 2.0 + roadOffset) % (13 * 2.0);
        if (x < -13) x += 13 * 2.0;
        if (x > 13) x -= 13 * 2.0;
        m.position.x = x;
      });

      wheelAngle += driveSpeed * 1.85;
      model.spinWheels.forEach((w) => {
        w.rotation.z = wheelAngle;
      });

      const steerAngle = -smoothCursorX * 0.36;
      model.frontPivots.forEach((p) => {
        p.rotation.y = steerAngle;
      });

      model.car.position.x = Math.sin(smoothScrollRatio * Math.PI * 2) * 0.32;
      model.car.position.z =
        Math.sin(smoothScrollRatio * Math.PI) * 0.16 + smoothCursorX * 0.42;
      model.car.position.y = Math.sin(clock * 2.4) * 0.006;

      model.car.rotation.y =
        Math.sin(smoothScrollRatio * Math.PI * 2) * 0.12 - smoothCursorX * 0.4;
      model.car.rotation.z =
        Math.max(-0.035, Math.min(0.035, scrollVelocity * 0.035)) +
        smoothCursorY * 0.025;

      const idleOrbit = cursorActive ? 0 : Math.sin(clock * 0.35) * 0.14;
      const camAngle =
        -2.38 +
        smoothScrollRatio * Math.PI * 1.25 +
        smoothCursorX * 0.68 +
        idleOrbit;
      const radius = 6.2 - Math.sin(smoothScrollRatio * Math.PI) * 0.3;
      const camY =
        1.75 - smoothCursorY * 0.45 + Math.sin(smoothScrollRatio * Math.PI) * 0.25;

      camera.position.x = Math.cos(camAngle) * radius;
      camera.position.z = Math.sin(camAngle) * radius;
      camera.position.y = Math.max(0.85, camY);
      camera.lookAt(
        model.car.position.x * 0.35,
        0.48,
        model.car.position.z * 0.35
      );

      renderer.render(scene, camera);
    }

    animate();
  };
})();
