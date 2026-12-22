/**
 * Noor Al-Ilm: procedural 3D model library (no DOM access, unit-testable in Node).
 *
 *  HERO  "Noor Armillary":  instanced Muqarnas dome (108 hand-placed pointed-arch
 *        niches in 6 staggered rings), two 16-fold girih star halos, a gold bead
 *        belt, a gyroscope of three rings around a faceted iridescent crystal core.
 *  1     "Crescent Noor":   gold crescent with deep bevel, rub el hizb gem, halo.
 *  2     "Woven Knot":      (2,5) torus knot in cobalt clearcoat + travelling gold bead.
 *  3     "Fanous Lantern":  lathe lantern (8 facets), gold cap/base/chain, inner light.
 *  4     "Mihrab Arch":     pointed-arch frame with a rippling shader niche.
 */
import * as THREE from 'three';

export const PALETTE = {
  light: {
    cobalt: 0x627496, cobaltDeep: 0x4b5b7a, sky: 0x9eb2cc, teal: 0x739691,
    gold: 0xb39f74, goldBright: 0xc0ae86, ceramic: 0xe9eef6,
    glass: 0xb0c2d8, glassEmissive: 0x8ea4bf, glow: 0x94aac8, glowOpacity: 0.03,
    additive: false, coreEmissive: 0x8ea4bf, coreIntensity: 0.06,
    lantern: 0xcfb88a, line: 0x7c8fad, lineOpacity: 0.14,
    particle: 0x94aac8, particleOpacity: 0.24,
    fog: 0xf1f5fc, exposure: 0.92, envIntensity: 0.48,
  },
  dark: {
    cobalt: 0x526890, cobaltDeep: 0x354666, sky: 0x7a95b8, teal: 0x618d88,
    gold: 0x9e8b60, goldBright: 0xae9c73, ceramic: 0x22334b,
    glass: 0x7590b2, glassEmissive: 0x466084, glow: 0x6884ab, glowOpacity: 0.05,
    additive: false, coreEmissive: 0x6884ab, coreIntensity: 0.1,
    lantern: 0xc2a878, line: 0x7f96b8, lineOpacity: 0.16,
    particle: 0x7f96b8, particleOpacity: 0.26,
    fog: 0x031427, exposure: 0.9, envIntensity: 0.34,
  },
};

/* ------------------------------------------------------------------ shapes */

export function pointedArchShape(width, height, spring) {
  const hw = width / 2;
  const rise = height - spring;
  const shape = new THREE.Shape();
  shape.moveTo(-hw, 0);
  shape.lineTo(-hw, spring);
  shape.bezierCurveTo(-hw, spring + rise * 0.62, -hw * 0.22, height - rise * 0.16, 0, height);
  shape.bezierCurveTo(hw * 0.22, height - rise * 0.16, hw, spring + rise * 0.62, hw, spring);
  shape.lineTo(hw, 0);
  shape.closePath();
  return shape;
}

export function starShape(points, outer, inner) {
  const shape = new THREE.Shape();
  const total = points * 2;
  for (let i = 0; i < total; i += 1) {
    const r = i % 2 === 0 ? outer : inner;
    const a = (i / total) * Math.PI * 2 - Math.PI / 2;
    const x = Math.cos(a) * r;
    const y = Math.sin(a) * r;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  shape.closePath();
  return shape;
}

export function crescentShape(R, r, d) {
  const x0 = (d * d + R * R - r * r) / (2 * d);
  const y0 = Math.sqrt(Math.max(R * R - x0 * x0, 0.0001));
  const alpha = Math.atan2(y0, x0);
  const gamma = Math.atan2(y0, Math.abs(x0 - d));
  const shape = new THREE.Shape();
  shape.absarc(0, 0, R, alpha, Math.PI * 2 - alpha, false);
  shape.absarc(d, 0, r, Math.PI + gamma, Math.PI - gamma, true);
  shape.closePath();
  return shape;
}

function circleHole(radius) {
  const hole = new THREE.Path();
  hole.absarc(0, 0, radius, 0, Math.PI * 2, true);
  return hole;
}

/** Point on a (p,q) torus knot, matching THREE.TorusKnotGeometry's parametrisation. */
export function torusKnotPoint(u, radius, p, q, out) {
  const qp = (q / p) * u;
  const cs = Math.cos(qp);
  return out.set(
    radius * (2 + cs) * 0.5 * Math.cos(u),
    radius * (2 + cs) * 0.5 * Math.sin(u),
    radius * Math.sin(qp) * 0.5,
  );
}

/* ------------------------------------------------------------------ factory */

export function createModels({ glowTexture }) {
  const disposables = [];
  const track = (o) => { disposables.push(o); return o; };

  /* ---- materials (matte satin stone, brushed brass, soft frosted glass) ---- */
  const mats = {
    cobalt: track(new THREE.MeshPhysicalMaterial({
      color: 0x627496, metalness: 0.16, roughness: 0.66, clearcoat: 0,
    })),
    cobaltDeep: track(new THREE.MeshPhysicalMaterial({
      color: 0x4b5b7a, metalness: 0.14, roughness: 0.7, clearcoat: 0,
    })),
    gold: track(new THREE.MeshStandardMaterial({ color: 0xb39f74, metalness: 0.36, roughness: 0.62 })),
    goldBright: track(new THREE.MeshStandardMaterial({
      color: 0xc0ae86, metalness: 0.38, roughness: 0.56, emissive: 0x000000, emissiveIntensity: 0,
    })),
    ceramic: track(new THREE.MeshPhysicalMaterial({
      color: 0xe9eef6, metalness: 0.04, roughness: 0.72, clearcoat: 0,
    })),
    dome: track(new THREE.MeshPhysicalMaterial({
      color: 0xffffff, metalness: 0.12, roughness: 0.72, clearcoat: 0,
    })),
    crystal: track(new THREE.MeshPhysicalMaterial({
      color: 0x739691, metalness: 0.12, roughness: 0.52, clearcoat: 0, flatShading: true,
      iridescence: 0, emissive: 0x8ea4bf, emissiveIntensity: 0.06,
    })),
    glass: track(new THREE.MeshPhysicalMaterial({
      color: 0xb0c2d8, transparent: true, opacity: 0.34, roughness: 0.55, metalness: 0,
      side: THREE.DoubleSide, emissive: 0x8ea4bf, emissiveIntensity: 0.08, depthWrite: false,
    })),
    flame: track(new THREE.MeshBasicMaterial({ color: 0xcfb88a })),
    line: track(new THREE.LineBasicMaterial({ color: 0x7c8fad, transparent: true, opacity: 0.14 })),
    goldLine: track(new THREE.LineBasicMaterial({ color: 0xc0ae86, transparent: true, opacity: 0.28 })),
  };

  const glowSprites = [];
  function makeGlow(scale, kind = 'glow') {
    const mat = track(new THREE.SpriteMaterial({
      map: glowTexture, color: 0x3b82f6, transparent: true, opacity: 0.25,
      depthWrite: false, fog: false,
    }));
    const sprite = new THREE.Sprite(mat);
    sprite.scale.setScalar(scale);
    sprite.userData.kind = kind;
    glowSprites.push(sprite);
    return sprite;
  }

  const addEdges = (mesh, material = mats.line, threshold = 25) => {
    const edges = track(new THREE.EdgesGeometry(mesh.geometry, threshold));
    mesh.add(new THREE.LineSegments(edges, material));
  };

  /* ================================================================ HERO */
  const hero = new THREE.Group();
  hero.userData = { spinBoost: 0 };

  const heroGlow = makeGlow(17);
  heroGlow.position.z = -2.6;
  hero.add(heroGlow);

  // Muqarnas dome: staggered rings of pointed-arch niches forming a bowl.
  const nicheGeo = track(new THREE.ExtrudeGeometry(pointedArchShape(0.5, 0.95, 0.42), {
    depth: 0.18, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.035,
    bevelSegments: 2, curveSegments: 10,
  }));
  nicheGeo.center();

  const RING_RADII = [1.45, 2.15, 2.85, 3.55, 4.25, 4.95];
  const ringCounts = RING_RADII.map((r) => Math.round((2 * Math.PI * r) / 1.08 / 4) * 4);
  const cellCount = ringCounts.reduce((a, b) => a + b, 0);
  const dome = new THREE.InstancedMesh(nicheGeo, mats.dome, cellCount);
  const cellMeta = [];
  {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const qz = new THREE.Quaternion();
    const qx = new THREE.Quaternion();
    const pos = new THREE.Vector3();
    const scl = new THREE.Vector3();
    const AX = new THREE.Vector3(1, 0, 0);
    const AZ = new THREE.Vector3(0, 0, 1);
    let idx = 0;
    RING_RADII.forEach((r, ring) => {
      const n = ringCounts[ring];
      const stagger = ring % 2 === 0 ? 0 : Math.PI / n;
      const tilt = Math.atan(0.14 * r);
      for (let k = 0; k < n; k += 1) {
        const a = (k / n) * Math.PI * 2 + stagger;
        qz.setFromAxisAngle(AZ, a - Math.PI / 2);
        qx.setFromAxisAngle(AX, -tilt);
        q.multiplyQuaternions(qz, qx);
        pos.set(Math.cos(a) * r, Math.sin(a) * r, -0.07 * r * r);
        scl.set(((2 * Math.PI * r) / n / 0.5) * 0.94, 0.8 + ring * 0.02, 1 + ring * 0.12);
        m.compose(pos, q, scl);
        dome.setMatrixAt(idx, m);
        cellMeta.push({ ring, parity: k % 2 });
        idx += 1;
      }
    });
    dome.instanceMatrix.needsUpdate = true;
  }
  hero.add(dome);
  const hitDisc = new THREE.Mesh(
    track(new THREE.CircleGeometry(5.2, 32)),
    track(new THREE.MeshBasicMaterial({ visible: false })),
  );
  hitDisc.position.z = -0.5;
  hero.add(hitDisc);

  // Two interleaved 16-fold girih star bands.
  function makeStarBand(inner, rotation, z, scale) {
    const shape = starShape(16, 6.0, 5.25);
    shape.holes.push(circleHole(inner));
    const geo = track(new THREE.ExtrudeGeometry(shape, {
      depth: 0.16, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.03, bevelSegments: 2,
    }));
    const mesh = new THREE.Mesh(geo, mats.cobaltDeep);
    mesh.rotation.z = rotation;
    mesh.position.z = z;
    mesh.scale.setScalar(scale);
    addEdges(mesh, mats.goldLine, 30);
    return mesh;
  }
  const haloA = makeStarBand(4.95, 0, -1.9, 1);
  const haloB = makeStarBand(4.95, Math.PI / 16, -2.25, 0.93);
  haloB.material = mats.cobalt;
  hero.add(haloA, haloB);

  // Gold bead belt riding a thin ring outside the halos.
  const belt = new THREE.Group();
  belt.position.z = -2.0;
  const beltRing = new THREE.Mesh(track(new THREE.TorusGeometry(6.55, 0.022, 12, 160)), mats.gold);
  belt.add(beltRing);
  const BEADS = 32;
  const beads = new THREE.InstancedMesh(track(new THREE.SphereGeometry(0.11, 16, 16)), mats.goldBright, BEADS);
  {
    const m = new THREE.Matrix4();
    for (let i = 0; i < BEADS; i += 1) {
      const a = (i / BEADS) * Math.PI * 2;
      m.makeTranslation(Math.cos(a) * 6.55, Math.sin(a) * 6.55, 0);
      beads.setMatrixAt(i, m);
    }
    beads.instanceMatrix.needsUpdate = true;
  }
  belt.add(beads);
  hero.add(belt);

  // Core: iridescent faceted crystal inside a three-ring gyroscope.
  const core = new THREE.Group();
  core.position.z = 0.35;
  const crystal = new THREE.Mesh(track(new THREE.IcosahedronGeometry(0.62, 1)), mats.crystal);
  addEdges(crystal, mats.goldLine, 20);
  const coreGlow = makeGlow(3.6, 'core');
  core.add(crystal, coreGlow);
  const gyros = [1.0, 1.3, 1.62].map((radius, i) => {
    const g = new THREE.Group();
    const ring = new THREE.Mesh(track(new THREE.TorusGeometry(radius, 0.016 + i * 0.004, 12, 120)), i === 1 ? mats.goldBright : mats.gold);
    const bead = new THREE.Mesh(track(new THREE.SphereGeometry(0.07 + i * 0.01, 16, 16)), mats.goldBright);
    bead.position.set(radius, 0, 0);
    g.add(ring, bead);
    g.rotation.set(0.6 + i * 0.7, i * 0.9, i * 0.5);
    core.add(g);
    return g;
  });
  hero.add(core);

  /* ============================================================ SCULPTURES */
  const sculptures = [];
  function register(group, cfg) {
    group.userData = {
      ...cfg, spinBoost: 0, hoverScale: 1, targetScale: 1,
      baseRot: cfg.baseRot.clone(),
    };
    sculptures.push(group);
  }

  /* --- 1. Crescent Noor --- */
  const crescent = new THREE.Group();
  {
    const geo = track(new THREE.ExtrudeGeometry(crescentShape(1.15, 0.92, 0.46), {
      depth: 0.34, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.09,
      bevelSegments: 8, curveSegments: 64,
    }));
    geo.center();
    const body = new THREE.Mesh(geo, mats.goldBright);
    crescent.add(body);
    const halo = new THREE.Mesh(track(new THREE.TorusGeometry(1.5, 0.02, 12, 120)), mats.gold);
    halo.userData.spin = 0.25;
    crescent.add(halo);
    // rub el hizb gem: two squares of beveled cobalt + faceted center jewel
    const gemGroup = new THREE.Group();
    gemGroup.position.set(0.5, 0, 0.05);
    const sq = track(new THREE.BoxGeometry(0.46, 0.46, 0.14));
    const a = new THREE.Mesh(sq, mats.cobalt);
    const b = new THREE.Mesh(sq, mats.cobalt);
    b.rotation.z = Math.PI / 4;
    const jewel = new THREE.Mesh(track(new THREE.OctahedronGeometry(0.15, 0)), mats.crystal);
    jewel.position.z = 0.1;
    gemGroup.add(a, b, jewel);
    gemGroup.userData.spin = 0.6;
    crescent.add(gemGroup);
    crescent.userData.spinners = [halo, gemGroup];
    const g = makeGlow(5, 'soft');
    g.position.z = -0.6;
    crescent.add(g);
  }
  register(crescent, {
    id: 'crescent', anchorDesktop: new THREE.Vector3(-7.4, 3.2, -1.5), anchorCompact: new THREE.Vector3(-3.1, 3.7, -2),
    parallaxDepth: 0.55, floatAmp: 0.26, floatSpeed: 0.8, floatPhase: 0, scrollPhase: 0.4,
    baseRot: new THREE.Euler(0.1, 0.3, 0.35), size: 1,
  });

  /* --- 2. Woven Knot --- */
  const knot = new THREE.Group();
  const KNOT_R = 0.95;
  const knotBead = new THREE.Mesh(track(new THREE.SphereGeometry(0.11, 20, 20)), mats.goldBright);
  {
    const geo = track(new THREE.TorusKnotGeometry(KNOT_R, 0.17, 260, 24, 2, 5));
    const mesh = new THREE.Mesh(geo, mats.cobalt);
    knot.add(mesh, knotBead);
    // fine gold wire knot wrapping the same path at a larger radius: reads as strapwork
    const wire = new THREE.Mesh(
      track(new THREE.TorusKnotGeometry(KNOT_R * 1.0, 0.185, 260, 6, 2, 5)), mats.goldLine,
    );
    wire.material = track(new THREE.MeshBasicMaterial({ color: 0xe9b64c, wireframe: true, transparent: true, opacity: 0.12 }));
    knot.add(wire);
    mats.knotWire = wire.material;
    const g = makeGlow(5, 'soft');
    g.position.z = -0.8;
    knot.add(g);
  }
  register(knot, {
    id: 'knot', anchorDesktop: new THREE.Vector3(7.2, 3.0, -2), anchorCompact: new THREE.Vector3(3.2, 3.5, -2.2),
    parallaxDepth: -0.6, floatAmp: 0.28, floatSpeed: 0.7, floatPhase: 1.8, scrollPhase: 1.7,
    baseRot: new THREE.Euler(0.4, -0.3, 0.1), size: 1,
  });

  /* --- 3. Fanous Lantern --- */
  const lantern = new THREE.Group();
  const lanternLight = new THREE.PointLight(0xd6b87c, 2.2, 8, 1.8);
  const flame = new THREE.Mesh(track(new THREE.SphereGeometry(0.14, 16, 16)), mats.flame);
  const swing = new THREE.Group();
  {
    swing.position.y = 1.55;
    const body = new THREE.Group();
    body.position.y = -3.25;
    const P = (r, y) => new THREE.Vector2(r, y);
    const glassGeo = track(new THREE.LatheGeometry([
      P(0.001, 0.15), P(0.3, 0.15), P(0.52, 0.55), P(0.6, 0.95), P(0.52, 1.35), P(0.36, 1.58), P(0.001, 1.58),
    ], 8));
    const glassMesh = new THREE.Mesh(glassGeo, mats.glass);
    glassMesh.renderOrder = 2;
    body.add(glassMesh);
    const frame = new THREE.LineSegments(track(new THREE.EdgesGeometry(glassGeo, 1)), mats.goldLine);
    frame.scale.setScalar(1.012);
    body.add(frame);
    const capGeo = track(new THREE.LatheGeometry([
      P(0.001, 1.52), P(0.44, 1.52), P(0.4, 1.68), P(0.31, 1.86), P(0.16, 2.06), P(0.07, 2.22), P(0.001, 2.3),
    ], 8));
    const baseGeo = track(new THREE.LatheGeometry([
      P(0.001, 0), P(0.2, 0), P(0.27, 0.07), P(0.36, 0.17), P(0.001, 0.17),
    ], 8));
    body.add(new THREE.Mesh(capGeo, mats.gold), new THREE.Mesh(baseGeo, mats.gold));
    const finial = new THREE.Mesh(track(new THREE.SphereGeometry(0.085, 16, 16)), mats.goldBright);
    finial.position.y = 2.36;
    body.add(finial);
    flame.position.y = 0.82;
    lanternLight.position.y = 0.82;
    const flameGlow = makeGlow(2.4, 'lantern');
    flameGlow.position.y = 0.82;
    body.add(flame, lanternLight, flameGlow);
    const chain = new THREE.Mesh(track(new THREE.CylinderGeometry(0.018, 0.018, 0.9, 8)), mats.gold);
    chain.position.y = -3.25 + 2.4 + 0.45;
    swing.add(body, chain);
    lantern.add(swing);
    lantern.userData.swing = swing;
  }
  register(lantern, {
    id: 'lantern', anchorDesktop: new THREE.Vector3(-7.0, -1.1, -1.5), anchorCompact: new THREE.Vector3(-3.0, -2.6, -2),
    parallaxDepth: -0.45, floatAmp: 0.12, floatSpeed: 0.6, floatPhase: 3.1, scrollPhase: 2.6,
    baseRot: new THREE.Euler(0, 0.25, 0), size: 0.9,
  });

  /* --- 4. Mihrab Arch --- */
  const arch = new THREE.Group();
  const archUniforms = {
    uTime: { value: 0 }, uA: { value: new THREE.Color(0x12308f) },
    uB: { value: new THREE.Color(0x2f9bf0) }, uH: { value: 2.5 },
  };
  {
    const frameShape = pointedArchShape(2.2, 3.1, 1.3);
    frameShape.holes.push(pointedArchShape(1.66, 2.6, 1.15));
    const frameGeo = track(new THREE.ExtrudeGeometry(frameShape, {
      depth: 0.32, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.06, bevelSegments: 4, curveSegments: 24,
    }));
    frameGeo.translate(0, -1.55, -0.16);
    const frameMesh = new THREE.Mesh(frameGeo, mats.cobalt);
    addEdges(frameMesh, mats.goldLine, 30);
    arch.add(frameMesh);

    const panelGeo = track(new THREE.ShapeGeometry(pointedArchShape(1.66, 2.6, 1.15), 24));
    panelGeo.translate(0, -1.3, 0);
    const panelMat = track(new THREE.ShaderMaterial({
      uniforms: archUniforms, transparent: true, side: THREE.DoubleSide,
      vertexShader: 'varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: `
        uniform float uTime; uniform vec3 uA; uniform vec3 uB; uniform float uH; varying vec2 vP;
        void main(){
          float g = clamp((vP.y + 1.3) / uH, 0.0, 1.0);
          vec3 c = mix(uA, uB, pow(g, 0.8));
          float d = length(vP - vec2(0.0, 0.25));
          float ripple = sin(d * 11.0 - uTime * 1.8) * 0.5 + 0.5;
          float a = atan(vP.x, vP.y - 0.25);
          float rays = pow(abs(sin(a * 8.0 + uTime * 0.25)), 6.0);
          c += uB * (0.07 * ripple * (1.0 - g * 0.5) + 0.06 * rays * (1.0 - d * 0.4));
          gl_FragColor = vec4(c, 0.78);
          #include <colorspace_fragment>
        }`,
    }));
    const panel = new THREE.Mesh(panelGeo, panelMat);
    panel.position.z = -0.02;
    arch.add(panel);
    const key = new THREE.Mesh(track(new THREE.OctahedronGeometry(0.17, 0)), mats.crystal);
    key.position.set(0, 1.55, 0.3);
    key.userData.spin = 1.2;
    arch.add(key);
    const lamp = new THREE.Mesh(track(new THREE.SphereGeometry(0.07, 12, 12)), mats.goldBright);
    lamp.position.set(0, 1.15, 0.28);
    arch.add(lamp);
    arch.userData.spinners = [key];
    const g = makeGlow(6, 'soft');
    g.position.z = -0.8;
    arch.add(g);
  }
  register(arch, {
    id: 'arch', anchorDesktop: new THREE.Vector3(7.0, -2.0, -1.5), anchorCompact: new THREE.Vector3(3.2, -2.9, -2.2),
    parallaxDepth: 0.55, floatAmp: 0.2, floatSpeed: 0.75, floatPhase: 4.4, scrollPhase: 3.5,
    baseRot: new THREE.Euler(-0.06, -0.38, 0), size: 0.9,
  });

  /* ============================================================ PARTICLES */
  const PARTICLES = 70;
  const pPos = new Float32Array(PARTICLES * 3);
  const pSpeed = new Float32Array(PARTICLES);
  for (let i = 0; i < PARTICLES; i += 1) {
    pPos[i * 3] = (Math.random() - 0.5) * 24;
    pPos[i * 3 + 1] = (Math.random() - 0.5) * 14;
    pPos[i * 3 + 2] = -9 + Math.random() * 8;
    pSpeed[i] = 0.08 + Math.random() * 0.22;
  }
  const pGeo = track(new THREE.BufferGeometry());
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  const pMat = track(new THREE.PointsMaterial({
    color: 0x2b6cf0, size: 0.18, map: glowTexture, transparent: true, opacity: 0.3,
    depthWrite: false, sizeAttenuation: true,
  }));
  const particles = new THREE.Points(pGeo, pMat);

  /* ================================================================ THEME */
  const tmpA = new THREE.Color();
  const tmpB = new THREE.Color();
  function applyTheme(name) {
    const p = PALETTE[name] || PALETTE.light;
    mats.cobalt.color.setHex(p.cobalt);
    mats.cobaltDeep.color.setHex(p.cobaltDeep);
    mats.gold.color.setHex(p.gold);
    mats.goldBright.color.setHex(p.goldBright);
    mats.ceramic.color.setHex(p.ceramic);
    mats.crystal.color.setHex(p.teal);
    mats.crystal.emissive.setHex(p.coreEmissive);
    mats.crystal.userData.base = p.coreIntensity;
    mats.glass.color.setHex(p.glass);
    mats.glass.emissive.setHex(p.glassEmissive);
    mats.flame.color.setHex(p.lantern);
    lanternLight.color.setHex(p.lantern);
    mats.line.color.setHex(p.line);
    mats.line.opacity = p.lineOpacity;
    mats.goldLine.color.setHex(p.goldBright);
    if (mats.knotWire) mats.knotWire.color.setHex(p.goldBright);
    pMat.color.setHex(p.particle);
    pMat.opacity = p.particleOpacity;
    pMat.blending = p.additive ? THREE.AdditiveBlending : THREE.NormalBlending;
    pMat.needsUpdate = true;
    archUniforms.uA.value.setHex(p.cobaltDeep);
    archUniforms.uB.value.setHex(p.sky);

    glowSprites.forEach((s) => {
      const kind = s.userData.kind;
      const color = kind === 'lantern' ? p.lantern : kind === 'core' ? p.coreEmissive : p.glow;
      s.material.color.setHex(color);
      s.material.blending = p.additive ? THREE.AdditiveBlending : THREE.NormalBlending;
      const k = kind === 'lantern' ? 1.6 : kind === 'core' ? 1.3 : kind === 'soft' ? 0.7 : 1;
      s.material.opacity = Math.min(1, p.glowOpacity * k);
      s.material.needsUpdate = true;
    });

    // Muqarnas gradient: sky at the heart, cobalt toward the rim, gold outer ring.
    tmpA.setHex(p.sky);
    tmpB.setHex(p.cobalt);
    const gold = new THREE.Color(p.gold);
    const c = new THREE.Color();
    cellMeta.forEach((meta, i) => {
      const t = meta.ring / (RING_RADII.length - 1);
      c.copy(tmpA).lerp(tmpB, t);
      if (meta.ring === RING_RADII.length - 1) c.lerp(gold, 0.65);
      if (meta.parity === 1) c.multiplyScalar(0.84);
      dome.setColorAt(i, c);
    });
    if (dome.instanceColor) dome.instanceColor.needsUpdate = true;
    return p;
  }
  applyTheme('light');

  /* ================================================================ UPDATE */
  function update(t, dt, s) {
    const speed = s.thinking ? 3 : 1;
    hero.userData.spinBoost *= Math.exp(-dt * 2.4);
    dome.rotation.z += (0.035 * speed + hero.userData.spinBoost) * dt + s.scrollDelta * 0.0009;
    haloA.rotation.z -= (0.02 * speed + hero.userData.spinBoost * 0.4) * dt;
    haloB.rotation.z += (0.028 * speed) * dt;
    belt.rotation.z += 0.07 * speed * dt;
    gyros.forEach((g, i) => {
      g.rotation.x += dt * (0.35 + i * 0.18) * speed;
      g.rotation.y += dt * (0.5 - i * 0.12) * speed;
    });
    crystal.rotation.y += dt * 0.5 * speed;
    crystal.rotation.x += dt * 0.25 * speed;
    const pulse = 1 + Math.sin(t * (s.thinking ? 6 : 1.6)) * (s.thinking ? 0.09 : 0.04) + s.typingPulse * 0.08;
    core.scale.setScalar(pulse);
    mats.crystal.emissiveIntensity = (mats.crystal.userData.base || 0.6) * (s.thinking ? 1.5 : 1) * pulse;
    heroGlow.material.rotation = t * 0.02;

    archUniforms.uTime.value = t;

    // Travelling gold bead on the knot
    torusKnotPoint(t * 0.9, KNOT_R, 2, 5, knotBead.position);

    // lantern sways like a real hanging fanous; flame flickers
    swing.rotation.z = Math.sin(t * 1.1) * 0.07 + Math.sin(t * 2.3) * 0.015;
    swing.rotation.x = Math.cos(t * 0.9) * 0.035;
    const flick = 1 + Math.sin(t * 9) * 0.05 + Math.sin(t * 13.7) * 0.04;
    flame.scale.setScalar(flick);
    lanternLight.intensity = 2.2 * flick;

    sculptures.forEach((group) => {
      const u = group.userData;
      if (!u.basePos) return;
      const bobY = Math.sin(t * u.floatSpeed + u.floatPhase) * u.floatAmp;
      const bobZ = Math.cos(t * u.floatSpeed * 0.8 + u.floatPhase) * 0.18;
      // Keep scroll/parallax drift tight so corner sculptures never wander over text
      const sx = Math.sin(s.scroll * 0.001 + u.scrollPhase) * 0.14;
      const sy = Math.cos(s.scroll * 0.0008 + u.scrollPhase) * 0.22;
      group.position.set(
        u.basePos.x + s.pointerX * u.parallaxDepth * 0.35 + sx,
        u.basePos.y + bobY * 0.65 + s.pointerY * u.parallaxDepth * 0.3 + sy,
        u.basePos.z + bobZ * 0.6,
      );
      u.spinBoost *= Math.exp(-dt * 3.2);
      group.rotation.x = u.baseRot.x + Math.sin(t * 0.55 + u.floatPhase) * 0.12 - s.pointerY * 0.16;
      group.rotation.y = u.baseRot.y + Math.cos(t * 0.5 + u.floatPhase) * 0.2 + s.pointerX * 0.22 + u.spinBoost + s.scroll * 0.0006 * (u.parallaxDepth > 0 ? 1 : -1);
      group.rotation.z = u.baseRot.z + Math.sin(t * 0.4 + u.floatPhase) * 0.06;
      u.hoverScale += (u.targetScale - u.hoverScale) * Math.min(1, dt * 8);
      group.scale.setScalar((u.layoutScale || 1) * u.size * u.hoverScale);
      (group.userData.spinners || []).forEach((sp) => { sp.rotation.z += dt * (sp.userData.spin || 0.3); });
    });

    // Rising motes wrap around instead of leaving the frame
    const arr = pGeo.attributes.position.array;
    for (let i = 0; i < PARTICLES; i += 1) {
      arr[i * 3 + 1] += pSpeed[i] * dt * (s.thinking ? 2.5 : 1);
      if (arr[i * 3 + 1] > 7) arr[i * 3 + 1] = -7;
    }
    pGeo.attributes.position.needsUpdate = true;
    particles.rotation.y = t * 0.012;
  }

  function dispose() {
    disposables.forEach((d) => d.dispose && d.dispose());
    dome.dispose();
    beads.dispose();
  }

  return {
    hero, sculptures, hitDisc, particles, lanternLight,
    applyTheme, update, dispose, palette: PALETTE,
    stats: { cellCount, ringCounts },
  };
}
