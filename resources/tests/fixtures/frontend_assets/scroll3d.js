/* =========================================================
   LUMEN — scroll 3D animation system
   - Fixed 3D parallax background layers (scroll-driven drift + rotate)
   - Section 3D tilt based on scroll progress
   - Hero composition 3D tilt (moved toward scroll position)
   - 3D entrance for .reveal-3d elements
   - Respects prefers-reduced-motion and disables when no WebGL/scroll support needed
   ========================================================= */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // =========================================================
  // Scroll 3D animations
  // =========================================================
  // Skip the scroll-driven 3D when the user prefers reduced motion.
  if (reduceMotion) return;

  // Only run if the page actually scrolls (basic support check).
  var supportsScroll = typeof window.scrollY !== "undefined" && typeof requestAnimationFrame !== "undefined";
  if (!supportsScroll) return;

  // ---- Scroll progress helper: maps scrollY to 0..1 across the whole page ----
  var docHeight = document.documentElement.scrollHeight - window.innerHeight;
  function scrollProgress() {
    var y = window.scrollY;
    if (docHeight <= 0) return 0;
    return Math.min(y / docHeight, 1);
  }

  // ---- Fixed 3D parallax background layers ----
  var bgLayers = document.querySelectorAll(".scroll-3d-bg .layer");

  // Base translateZ for each layer (used for the scroll-driven Z motion).
  var layerBase = [];
  bgLayers.forEach(function (layer, i) {
    layerBase.push({
      x: (i - 1) * 40,
      y: (i - 1) * 30,
      z: -(i + 1) * 8,
    });
  });

  function updateBg(scrollProgress) {
    bgLayers.forEach(function (layer, i) {
      var base = layerBase[i];
      // Scroll-driven drift: layers translate toward the viewport center as you scroll.
      var offsetY = (scrollProgress - 0.5) * 400;
      var offsetX = (scrollProgress - 0.5) * 150;
      // Rotation increases with scroll progress (continuous 3D rotation).
      var rotX = base.x + scrollProgress * 60;
      var rotY = base.y + scrollProgress * 45;
      var rotZ = scrollProgress * 15;
      var z = base.z - scrollProgress * 120;

      layer.style.transform =
        "translate3d(" + offsetX + "px, " + offsetY + "px, " + z + "px) " +
        "rotateX(" + rotX + "deg) rotateY(" + rotY + "deg) rotateZ(" + rotZ + "deg)";
    });
  }

  // =========================================================
  // Section 3D tilt based on scroll progress
  // =========================================================
  var tiltSections = document.querySelectorAll(".section");

  function updateTilt(section, progress) {
    // Tilt is driven by the section's distance from the top of the viewport.
    var rect = section.getBoundingClientRect();
    var sectionCenter = rect.top + rect.height / 2;
    // progress here is the page scroll progress; map to a 0..1 tilt range.
    var localProgress = 1 - Math.max(0, Math.min(1, (sectionCenter - window.innerHeight * 0.5) / window.innerHeight));
    localProgress = Math.max(0, Math.min(1, localProgress));
    // Rotate slightly as a 3D tilt that varies across the section's travel.
    var tiltX = -localProgress * 14;
    var tiltY = localProgress * 10;
    section.style.setProperty("--tilt-x", tiltX + "deg");
    section.style.setProperty("--tilt", tiltY + "deg");
  }

  // =========================================================
  // Hero composition 3D tilt (moves toward scroll position for depth)
  // =========================================================
  var hero = document.querySelector(".hero");
  var heroFallback = document.querySelector(".hero-3d-fallback");
  var heroStage = hero ? hero.querySelector(".crystal-stage") : null;

  function updateHeroTilt(scrollProgress) {
    if (!heroStage) return;
    // When the hero is near the top, tilt is gentle; as you scroll past it, deepen the tilt.
    var heroTop = hero.getBoundingClientRect().top;
    var heroProgress = 1 - Math.max(0, Math.min(1, heroTop / window.innerHeight));
    var tiltX = -heroProgress * 10;
    var tiltY = heroProgress * 8;
    heroStage.style.setProperty("--tilt", tiltY + "deg");
    heroStage.style.setProperty("--tilt-x", (18 + tiltX) + "deg");
    heroStage.style.setProperty("--tilt", tiltY + "deg");
  }

  // =========================================================
  // Main scroll loop
  // =========================================================
  var scroll3dRAF = null;
  var scroll3dFrame = null;

  function onScroll() {
    if (scroll3dFrame) cancelAnimationFrame(scroll3dFrame);

    var progress = scrollProgress();

    // Update fixed background parallax layers.
    updateBg(progress);

    // Update section 3D tilts (only the tilt sections).
    tiltSections.forEach(function (section) {
      updateTilt(section, progress);
    });

    // Update hero composition tilt.
    updateHeroTilt(progress);

    // Schedule next frame.
    scroll3dFrame = requestAnimationFrame(function () {
      scroll3dRAF = requestAnimationFrame(onScroll);
    });
  }

  // Initial update on load.
  function initScroll3D() {
    var progress = scrollProgress();
    updateBg(progress);
    tiltSections.forEach(function (section) {
      updateTilt(section, progress);
    });
    updateHeroTilt(progress);
  }

  // Start the scroll loop (rAF based).
  initScroll3D();
  onScroll();

  // Resize handler: recompute document height for progress scaling.
  var onResize = function () {
    docHeight = document.documentElement.scrollHeight - window.innerHeight;
    initScroll3D();
  };
  window.addEventListener("resize", onResize, { passive: true });

  // Cleanup on page unload.
  window.addEventListener("pagehide", function () {
    if (scroll3dRAF) cancelAnimationFrame(scroll3dRAF);
  });
})();
