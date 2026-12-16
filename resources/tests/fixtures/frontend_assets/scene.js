/* =========================================================
   LUMEN — 3D scene: layered orbiting particle clusters + central core
   Renders a real WebGL 3D scene. If WebGL is unavailable
   (or prefers-reduced-motion is set) the CSS 3D crystal
   composition remains in place (see index.html / style.css).
   ========================================================= */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var heroFallback = document.querySelector(".hero-3d-fallback");

  // Only run if the fallback exists (it only appears in the page) and motion is allowed.
  if (!heroFallback || reduceMotion || typeof THREE === "undefined") {
    return;
  }

  var rand = function (min, max) { return min + Math.random() * (max - min); };

  var scene = new THREE.Scene();
  var camera = new THREE.PerspectiveCamera(55, window.innerWidth / Math.max(1, window.innerHeight * 0.5), 0.1, 100);
  camera.position.set(0, 0, 12);

  var renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  document.body.appendChild(renderer.domElement);

  // ---- Cluster configuration: each cluster is an orbiting group of particles ----
  var CLUSTERS = [
    { count: 320, radius: 9, ySpread: 5, phase: 0.0, colors: [0x4fe0c8, 0x4fe0c8], size: 0.05, opacity: 0.8 },
    { count: 320, radius: 6.5, ySpread: 4, phase: Math.PI * 0.5, colors: [0x7c6cf0, 0x6b5bff], size: 0.045, opacity: 0.75 },
    { count: 280, radius: 4, ySpread: 3, phase: Math.PI, colors: [0x7c6cf0, 0x4fe0c8], size: 0.04, opacity: 0.7 },
  ];

  // ---- Layer data: each layer owns its own position/velocity buffers ----
  var layers = [];
  CLUSTERS.forEach(function (c) {
    var count = c.count;
    var positions = new Float32Array(count * 3);
    var colors = new Float32Array(count * 3);
    var speeds = new Float32Array(count);
    var radii = new Float32Array(count);
    var phases = new Float32Array(count);

    for (var k = 0; k < count; k++) {
      var i = k;
      var t = Math.random() * Math.PI * 2;

      // Spread within the cluster's orbital radius.
      var r = rand(c.radius * 0.35, c.radius);
      var y = (Math.random() - 0.5) * c.ySpread;

      positions[i * 3] = Math.cos(t + c.phase) * r;
      positions[i * 3 + 1] = y + Math.sin(t * 1.7) * r * 0.25;
      positions[i * 3 + 2] = Math.sin(t + c.phase) * r;

      // Palette: mostly one of the cluster colors, some alternate.
      var palette = c.colors[Math.random() < 0.5 ? 0 : 1];
      colors[i * 3] = palette.r;
      colors[i * 3 + 1] = palette.g;
      colors[i * 3 + 2] = palette.b;

      speeds[i] = rand(0.2, 0.7);
      radii[i] = r;
      phases[i] = t;

      var geometry = new THREE.BufferGeometry();
      geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
      geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));
      var material = new THREE.PointsMaterial({
        size: c.size,
        vertexColors: true,
        transparent: true,
        opacity: c.opacity,
        depthWrite: false,
        blending: THREE.AdditiveBlending
      });
      var points = new THREE.Points(geometry, material);
      scene.add(points);
      layers.push({ layer: points, geometry: geometry, material: material, speeds: speeds, radii: radii, phases: phases, count: count });
    }
  });

  // ---- Central core: a small, brighter cluster concentrated near the origin ----
  var coreCount = 90;
  var corePositions = new Float32Array(coreCount * 3);
  var coreColors = new Float32Array(coreCount * 3);
  for (var ci = 0; ci < coreCount; ci++) {
    var ct = Math.random() * Math.PI * 2;
    var cr = rand(0.4, 2.2);
    corePositions[ci * 3] = Math.cos(ct) * cr;
    corePositions[ci * 3 + 1] = (Math.random() - 0.5) * 1.5;
    corePositions[ci * 3 + 2] = Math.sin(ct) * cr;
    var coreColor = new THREE.Color(0x4fe0c8);
    coreColors[ci * 3] = coreColor.r;
    coreColors[ci * 3 + 1] = coreColor.g;
    coreColors[ci * 3 + 2] = coreColor.b;
  }
  var coreGeometry = new THREE.BufferGeometry();
  coreGeometry.setAttribute("position", new THREE.BufferAttribute(corePositions, 3));
  coreGeometry.setAttribute("color", new THREE.BufferAttribute(coreColors, 3));
  var coreMaterial = new THREE.PointsMaterial({
    size: 0.08,
    vertexColors: true,
    transparent: true,
    opacity: 0.95,
    depthWrite: false,
    blending: THREE.AdditiveBlending
  });
  var corePoints = new THREE.Points(coreGeometry, coreMaterial);
  scene.add(corePoints);

  // ---- Animation state ----
  var clock = new THREE.Clock();

  function animate() {
    var t = clock.getElapsedTime();

    // Multi-axis 3D rotation per cluster layer (independent phases).
    layers.forEach(function (layer, idx) {
      var clusterRot = { x: 0, y: 0, z: 0 };
      clusterRot.x = Math.sin(t * 0.2 + idx * 0.4) * 0.5;
      clusterRot.y = Math.cos(t * 0.17 + idx * 0.35) * 0.5;
      clusterRot.z = Math.sin(t * 0.12 + idx * 0.5) * 0.3;
      layer.layer.rotation.x = clusterRot.x;
      layer.layer.rotation.y = clusterRot.y;
      layer.layer.rotation.z = clusterRot.z;

      // Richer orbital drift per particle (multi-frequency motion).
      var posArr = layer.geometry.attributes.position.array;
      var count = layer.count;
      for (var i = 0; i < count; i++) {
        var s = layer.speeds[i];
        var ph = layer.phases[i];
        var r = layer.radii[i];
        posArr[i * 3] += Math.cos(t * s + ph) * 0.0025;
        posArr[i * 3 + 1] += Math.sin(t * s * 1.3 + ph) * 0.0015 * r;
        posArr[i * 3 + 2] += Math.sin(t * s * 0.7 + ph * 1.2) * 0.0025;
        // Keep the flow inside a soft orbital band.
        if (Math.abs(posArr[i * 3]) + Math.abs(posArr[i * 3 + 2]) > r * 1.4) {
          posArr[i * 3] = Math.sign(posArr[i * 3]) * r * 1.4;
          posArr[i * 3 + 2] = Math.sign(posArr[i * 3 + 2]) * r * 1.4;
        }
      }
      layer.geometry.attributes.position.needsUpdate = true;
    });

    // Central core gentle rotation.
    corePoints.rotation.y = t * 0.15;
    corePoints.rotation.x = t * 0.1;

    // Slow camera orbit for a stronger 3D perspective.
    camera.position.x = Math.cos(t * 0.14) * 5;
    camera.position.y = Math.sin(t * 0.21) * 2.5;
    camera.position.z = 12 + Math.sin(t * 0.1) * 2.5;
    camera.lookAt(0, 0, 0);

    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  animate();

  // Resize handler.
  var onResize = function () {
    camera.aspect = window.innerWidth / Math.max(1, window.innerHeight * 0.5);
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight, false);
  };
  window.addEventListener("resize", onResize);

  // Cleanup on page unload.
  window.addEventListener("pagehide", function () {
    renderer.dispose();
    coreGeometry.dispose();
    coreMaterial.dispose();
    layers.forEach(function (layer) {
      layer.geometry.dispose();
      layer.material.dispose();
    });
  });
})();
