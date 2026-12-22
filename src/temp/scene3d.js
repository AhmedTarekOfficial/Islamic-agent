/**
 * Noor Al-Ilm: Three.js scene controller.
 * Models live in models3d.js. This file owns renderer, camera, interaction and
 * scroll reactivity. The canvas is pinned to the viewport (never page height),
 * so the scene keeps its proportions no matter how long the conversation gets.
 */
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { createModels, PALETTE } from './models3d.js?v=3';

function createGlowTexture() {
  const size = 128;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const grad = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.25, 'rgba(255,255,255,0.55)');
  grad.addColorStop(0.6, 'rgba(255,255,255,0.12)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function initNoorScene3D() {
  const canvas = document.getElementById('scene3d-canvas');
  if (!canvas) return null;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas, alpha: true, antialias: true, powerPreference: 'high-performance',
    });
  } catch {
    return null;
  }

  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const viewport = () => ({ w: window.innerWidth, h: Math.max(window.innerHeight, 1) });

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(viewport().w, viewport().h, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(PALETTE.light.fog, 0.018);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const roomEnv = new RoomEnvironment();
  const envTarget = pmrem.fromScene(roomEnv, 0.04);
  scene.environment = envTarget.texture;
  roomEnv.dispose();

  const camera = new THREE.PerspectiveCamera(42, viewport().w / viewport().h, 0.1, 120);
  camera.position.set(0, 0, 15.5);

  const hemi = new THREE.HemisphereLight(0xf8fafc, 0xdbeafe, 0.9);
  const key = new THREE.DirectionalLight(0xf8fafc, 0.85);
  key.position.set(6, 9, 10);
  const rimA = new THREE.PointLight(0x9fb4d2, 3.5, 36, 1.6);
  rimA.position.set(-9, 5, 5);
  const rimB = new THREE.PointLight(0x64799c, 2.5, 34, 1.6);
  rimB.position.set(9, -5, 4);
  scene.add(hemi, key, rimA, rimB);

  const glowTexture = createGlowTexture();
  const models = createModels({ glowTexture });
  models.hero.position.set(0, 3.6, -12.5);
  scene.add(models.hero, models.particles, ...models.sculptures);

  const state = {
    isDark: false, isThinking: false, isDocked: false, typingPulse: 0,
    pointerX: 0, pointerY: 0, smoothX: 0, smoothY: 0,
    scroll: 0, scrollSmooth: 0, paused: false,
  };

  function applyTheme(isDark) {
    state.isDark = Boolean(isDark);
    const p = models.applyTheme(state.isDark ? 'dark' : 'light');
    scene.fog.color.setHex(p.fog);
    hemi.color.setHex(state.isDark ? 0x98aecf : 0xf8fafc);
    hemi.groundColor.setHex(state.isDark ? 0x051120 : 0xdbeafe);
    hemi.intensity = state.isDark ? 0.65 : 0.9;
    key.color.setHex(state.isDark ? 0xc8d8ee : 0xf8fafc);
    key.intensity = state.isDark ? 0.72 : 0.85;
    rimA.color.setHex(state.isDark ? 0x7e96b8 : 0x9fb4d2);
    rimB.color.setHex(state.isDark ? 0x4d658a : 0x64799c);
    renderer.toneMappingExposure = p.exposure;
    scene.environmentIntensity = p.envIntensity;
    if (reduced.matches) renderer.render(scene, camera);
  }

  const dirSign = () => (document.documentElement.getAttribute('dir') === 'ltr' ? -1 : 1);

  function layout() {
    const { w, h } = viewport();
    const isDesktop = w >= 1024;
    const isWide = w >= 1280;
    const isMobile = w < 768;
    const sign = dirSign(); // +1 in RTL (sidebar on right/+X), -1 in LTR (sidebar on left/-X)

    // Compute exact visible half-extents at sculpture depth (z = -2.2, distance ~17.7)
    const dist = 17.7;
    const halfH = dist * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    const halfW = halfH * (w / h);

    // Place sculptures strictly in the outer frame margins, clear of the center reading column
    const edgeX = Math.max(4.6, halfW * 0.85);
    const topY = halfH * 0.64;
    const botY = -halfH * 0.62;

    const cornerSlots = {
      crescent: { side: -1, y: topY, z: -2.2 },   // Open side (left in RTL, right in LTR)
      lantern: { side: -1, y: botY + 0.5, z: -2.2 },
      knot: { side: 1, y: topY, z: -2.4 },        // Sidebar side (shown only on wide screens)
      arch: { side: 1, y: botY, z: -2.4 },
    };

    models.sculptures.forEach((g) => {
      const u = g.userData;
      const slot = cornerSlots[u.id] || { side: -1, y: topY, z: -2.2 };
      const x = slot.side * sign * edgeX;
      u.layoutScale = isWide ? 0.44 : isDesktop ? 0.36 : 0.32;
      u.basePos = new THREE.Vector3(x, slot.y, slot.z);

      // On mobile keep viewport 100% clear; on 768-1279px show only the open non-sidebar edge
      if (isMobile) {
        g.visible = false;
      } else if (!isWide && slot.side === 1) {
        g.visible = false;
      } else {
        g.visible = true;
      }
    });

    // Subtle upper architectural crown medallion: visible only on spacious desktop idle view
    const heroScale = isWide ? 0.34 : 0.28;
    models.hero.userData.baseScale = heroScale;
    models.hero.position.set(isDesktop ? -sign * (halfW * 0.12) : 0, halfH * 0.68, -12.5);
    models.hero.scale.setScalar(heroScale);
    models.hero.visible = isDesktop && !state.isDocked;
  }

  /* ---- interaction ---- */
  const raycaster = new THREE.Raycaster();
  const ndc = new THREE.Vector2(-9, -9);
  const shockwaves = [];
  const shockGeo = new THREE.TorusGeometry(0.95, 0.025, 12, 64);
  const UI_SELECTOR = 'button, a, input, textarea, form, aside, article, header';

  function rootOf(obj) {
    let cur = obj;
    while (cur) {
      if (models.sculptures.includes(cur)) return cur;
      cur = cur.parent;
    }
    return null;
  }

  function shock(position, worldScale = 1) {
    if (reduced.matches) return;
    const mat = new THREE.MeshBasicMaterial({
      color: state.isDark ? PALETTE.dark.sky : PALETTE.light.sky, transparent: true, opacity: 0.3,
    });
    const mesh = new THREE.Mesh(shockGeo, mat);
    mesh.position.copy(position);
    scene.add(mesh);
    shockwaves.push({ mesh, mat, age: 0, duration: 0.9, worldScale });
  }

  function onPointerMove(e) {
    const { w, h } = viewport();
    state.pointerX = (e.clientX / w) * 2 - 1;
    state.pointerY = -(e.clientY / h) * 2 + 1;
    ndc.set(state.pointerX, state.pointerY);
    if (reduced.matches) return;
    let hovered = null;
    if (!(e.target && e.target.closest && e.target.closest(UI_SELECTOR))) {
      raycaster.setFromCamera(ndc, camera);
      const visibleSculptures = models.sculptures.filter((g) => g.visible);
      const hit = raycaster.intersectObjects(visibleSculptures, true)[0];
      if (hit) hovered = rootOf(hit.object);
    }
    models.sculptures.forEach((g) => { g.userData.targetScale = g === hovered ? 1.14 : 1; });
    document.body.style.cursor = hovered ? 'pointer' : '';
  }

  function ripple(x, y) {
    if (reduced.matches) return;
    const layer = document.getElementById('bg-ripple-layer');
    if (!layer) return;
    const dim = 116;
    const el = document.createElement('div');
    el.className = 'bg-ripple-star text-light-secondary-container dark:text-dark-secondary';
    el.style.cssText = `left:${x}px;top:${y}px;width:${dim}px;height:${dim}px`;
    el.innerHTML = `<svg width="${dim}" height="${dim}" viewBox="0 0 100 100" fill="none">`
      + '<rect x="20" y="20" width="60" height="60" rx="6" stroke="currentColor" stroke-width="1.5"/>'
      + '<rect x="20" y="20" width="60" height="60" rx="6" stroke="currentColor" stroke-width="1.5" transform="rotate(45 50 50)"/>'
      + '<circle cx="50" cy="50" r="18" stroke="currentColor" stroke-width="1" stroke-dasharray="3 4"/></svg>';
    layer.appendChild(el);
    const done = () => el.remove();
    el.addEventListener('animationend', done, { once: true });
    window.setTimeout(done, 1050);
  }

  function onClick(e) {
    if (e.target && e.target.closest && e.target.closest(UI_SELECTOR)) return;
    const { w, h } = viewport();
    ndc.set((e.clientX / w) * 2 - 1, -(e.clientY / h) * 2 + 1);
    raycaster.setFromCamera(ndc, camera);
    const pickables = models.sculptures.filter((g) => g.visible);
    if (models.hero.visible) pickables.push(models.hitDisc);
    const hit = raycaster.intersectObjects(pickables, true)[0];
    if (hit) {
      const target = rootOf(hit.object);
      if (target) {
        target.userData.spinBoost = 7.5;
        shock(target.position);
      } else {
        models.hero.userData.spinBoost = 2.2;
        const p = new THREE.Vector3();
        models.hero.getWorldPosition(p);
        shock(p);
      }
      return;
    }
    ripple(e.clientX, e.clientY);
  }

  function onResize() {
    const { w, h } = viewport();
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h, false);
    layout();
    if (reduced.matches) renderer.render(scene, camera);
  }

  window.addEventListener('pointermove', onPointerMove, { passive: true });
  document.addEventListener('click', onClick);
  window.addEventListener('resize', onResize);
  document.addEventListener('visibilitychange', () => { state.paused = document.hidden; });

  layout();
  applyTheme(document.documentElement.classList.contains('dark'));

  /* ---- loop ---- */
  const clock = new THREE.Clock();
  let raf = null;

  function frame() {
    if (state.paused) return;
    const dt = Math.min(clock.getDelta(), 0.05);
    const t = clock.elapsedTime;

    state.smoothX += (state.pointerX - state.smoothX) * Math.min(1, dt * 4.5);
    state.smoothY += (state.pointerY - state.smoothY) * Math.min(1, dt * 4.5);

    // scroll is read from the real page position, so long chats keep animating the scene
    const prev = state.scrollSmooth;
    state.scroll = window.scrollY || 0;
    state.scrollSmooth += (state.scroll - state.scrollSmooth) * Math.min(1, dt * 5);
    const scrollDelta = state.scrollSmooth - prev;

    const targetZ = state.isDocked ? 17 : 15.5;
    camera.position.z += (targetZ - camera.position.z) * Math.min(1, dt * 3);
    camera.position.x = state.smoothX * 0.45 + Math.sin(state.scrollSmooth * 0.0009) * 0.7;
    camera.position.y = state.smoothY * 0.35 + Math.cos(state.scrollSmooth * 0.0007) * 0.45;
    camera.lookAt(0, 0, -3);

    models.hero.rotation.x = -state.smoothY * 0.1;
    models.hero.rotation.y = state.smoothX * 0.12;
    const heroBase = models.hero.userData.baseScale || 0.32;
    models.hero.scale.setScalar(heroBase * (1 + Math.sin(state.scrollSmooth * 0.002) * 0.02));

    models.update(t, dt, {
      thinking: state.isThinking, typingPulse: state.typingPulse,
      pointerX: state.smoothX, pointerY: state.smoothY,
      scroll: state.scrollSmooth, scrollDelta,
    });
    state.typingPulse = Math.max(0, state.typingPulse - dt * 2.4);

    for (let i = shockwaves.length - 1; i >= 0; i -= 1) {
      const sw = shockwaves[i];
      sw.age += dt;
      const k = sw.age / sw.duration;
      if (k >= 1) {
        scene.remove(sw.mesh);
        sw.mat.dispose();
        shockwaves.splice(i, 1);
      } else {
        const ease = 1 - (1 - k) ** 3;
        sw.mesh.scale.setScalar(0.3 + ease * 1.6);
        sw.mesh.rotation.z = ease * Math.PI * 0.5;
        sw.mat.opacity = 0.3 * (1 - k);
      }
    }
    renderer.render(scene, camera);
  }

  function loop() {
    raf = requestAnimationFrame(loop);
    frame();
  }

  if (reduced.matches) {
    models.sculptures.forEach((g) => {
      if (g.userData.basePos) g.position.copy(g.userData.basePos);
      g.rotation.copy(g.userData.baseRot);
      g.scale.setScalar((g.userData.layoutScale || 1) * g.userData.size);
    });
    renderer.render(scene, camera);
  } else {
    loop();
  }

  function dispose() {
    if (raf !== null) cancelAnimationFrame(raf);
    document.body.style.cursor = '';
    window.removeEventListener('pointermove', onPointerMove);
    document.removeEventListener('click', onClick);
    window.removeEventListener('resize', onResize);
    shockwaves.forEach((s) => { scene.remove(s.mesh); s.mat.dispose(); });
    shockGeo.dispose();
    models.dispose();
    glowTexture.dispose();
    envTarget.dispose();
    pmrem.dispose();
    renderer.dispose();
  }
  window.addEventListener('beforeunload', dispose);

  return {
    setTheme: applyTheme,
    setThinking(v) { state.isThinking = Boolean(v); },
    setDocked(v) {
      state.isDocked = Boolean(v);
      layout();
    },
    setDirection() { layout(); if (reduced.matches) renderer.render(scene, camera); },
    pulseTyping() { state.typingPulse = 1; },
    dispose,
  };
}

window.NoorScene3D = initNoorScene3D() || {
  setTheme() {}, setThinking() {}, setDocked() {}, setDirection() {}, pulseTyping() {}, dispose() {},
};
