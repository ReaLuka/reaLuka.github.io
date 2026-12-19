// Photogrammetry viewer for the home page (three.js, loaded via import map)
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// Loaded on demand by viewer.js after the visitor asks for the 3D preview
export function start(root) {
  const stage = root.querySelector('.sv-stage');
  const canvas = root.querySelector('canvas');
  const items = [...root.querySelectorAll('.sv-item')];
  const modeBtns = [...root.querySelectorAll('.sv-modes button')];
  const lightIn = root.querySelector('#sv-light');
  const loadEl = root.querySelector('.sv-load');
  const loadBar = root.querySelector('.sv-load i');
  const loadTxt = root.querySelector('.sv-load span');
  const titleEl = root.querySelector('.sv-title');
  const statsEl = root.querySelector('.sv-stats');
  const linkEl = root.querySelector('.sv-link');
  const dlEl = root.querySelector('.sv-dl');

  // ---------- renderer and scene ----------
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (e) {
    root.classList.add('sv-nogl');
    return null;
  }
  // resolution: at most 1.5x and a fixed pixel budget (keeps full screen light); halved budget if frames get slow
  // which GPU the browser gave us; software rendering gets a much smaller budget
  let gpu = '';
  try { const gl = renderer.getContext(); const ext = gl.getExtension('WEBGL_debug_renderer_info'); gpu = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); } catch (e) {}
  const software = /swiftshader|llvmpipe|software|basic render/i.test(gpu);
  const MAX_PIXELS = software ? 0.5e6 : 1.6e6;
  let budget = MAX_PIXELS, dpr = 1;
  renderer.toneMapping = THREE.AgXToneMapping;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  // lighting defaults: key from the side, soft fill from the environment, cool rim from behind
  const LIGHT = { key: 2.25, fill: 0.1, rim: 1.65, under: 2.6 };
  scene.environmentIntensity = LIGHT.fill;


  const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 100);
  camera.position.set(2.2, 1.2, 2.6);

  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.25;

  const sun = new THREE.DirectionalLight(0xfff4e6, LIGHT.key);
  const rim = new THREE.DirectionalLight(0xcfe0ff, LIGHT.rim);
  // soft warm bounce from below: only lights faces that look down, so undersides are not pitch black
  const under = new THREE.DirectionalLight(0xc2b4a2, LIGHT.under);
  scene.add(sun, sun.target, rim, rim.target, under, under.target);


  // ---------- view mode materials ----------
  const chanMat = (tex, mask, raw) => new THREE.ShaderMaterial({
    uniforms: { map: { value: tex }, mask: { value: mask } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: raw
      ? 'uniform sampler2D map; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(map, vUv).rgb, 1.0); }'
      : 'uniform sampler2D map; uniform vec4 mask; varying vec2 vUv; void main(){ float c = dot(texture2D(map, vUv), mask); gl_FragColor = vec4(vec3(c), 1.0); }',
  });
  // clay look: one color and roughness for every scan, with each scan's own normal map
  const CLAY = { color: '#b9b4ab', rough: 0.75 };
  const clayMats = [];
  const makeClay = (src) => {
    const m = new THREE.MeshStandardMaterial({ color: CLAY.color, roughness: CLAY.rough, metalness: 0 });
    if (src.normalMap) { m.normalMap = src.normalMap; m.normalScale.copy(src.normalScale); }
    clayMats.push(m);
    return m;
  };
  const wireBase = new THREE.MeshBasicMaterial({ color: 0x0b1733, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const wireLine = new THREE.MeshBasicMaterial({ color: 0xff5b3a, wireframe: true, transparent: true, opacity: 0.55 });
  const meshNormals = new THREE.MeshNormalMaterial();

  // ---------- state ----------
  let current = null;   // { group, meshes, radius, avail }
  let mode = 'lit';
  const AZ0 = 1.95, EL0 = 0.7;
  let azim = AZ0, elev = EL0;
  let token = 0;
  const cache = new Map();

  const draco = new DRACOLoader().setDecoderPath(root.dataset.draco);
  const loader = new GLTFLoader().setDRACOLoader(draco).setMeshoptDecoder(MeshoptDecoder);

  // ---------- render on demand ----------
  let needs = true, raf = 0, visible = true, slowFrames = 0, lastT = 0;
  const request = () => { needs = true; if (!raf && visible) raf = requestAnimationFrame(frame); };
  function frame() {
    raf = 0;
    const moving = controls.update();
    if (needs || moving) {
      const t0 = performance.now();
      renderer.render(scene, camera);
      if (dbg) { renderer.getContext().finish(); dbgTick(t0); }
      needs = false;
      slowFrames = (performance.now() - t0 > 20 || (lastT && t0 - lastT > 40)) ? slowFrames + 1 : Math.max(0, slowFrames - 1);
      lastT = t0;
      if (slowFrames > 20 && budget > MAX_PIXELS / 2.5) { budget /= 1.6; slowFrames = 0; resize(); }
    } else lastT = 0;
    if (visible && moving) raf = requestAnimationFrame(frame);
  }
  controls.addEventListener('change', request);

  // ?debug in the address: fps, render cost, resolution and GPU name
  const dbg = /[?&]debug\b/.test(location.search) ? Object.assign(document.createElement('pre'), { className: 'sv-debug' }) : null;
  let dbgN = 0, dbgT = performance.now(), dbgMs = 0;
  function dbgTick(t0) {
    dbgN++; dbgMs += performance.now() - t0;
    const now = performance.now();
    if (now - dbgT > 500) {
      const c = renderer.domElement;
      dbg.textContent = `${Math.round(dbgN * 1000 / (now - dbgT))} fps\nrender ${(dbgMs / dbgN).toFixed(1)} ms\n${c.width}x${c.height} @${dpr.toFixed(2)}\n${gpu}`;
      dbgN = 0; dbgMs = 0; dbgT = now;
    }
  }
  if (dbg) { dbg.textContent = gpu; stage.appendChild(dbg); }

  function resize() {
    const r = stage.getBoundingClientRect();
    const px = Math.max(r.width * r.height, 1);
    dpr = Math.max(0.5, Math.min(devicePixelRatio, 1.5, Math.sqrt(budget / px)));
    renderer.setPixelRatio(dpr);
    renderer.setSize(r.width, r.height, false);
    camera.aspect = r.width / Math.max(r.height, 1);
    camera.updateProjectionMatrix();
    request();
  }
  new ResizeObserver(resize).observe(stage);

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) request(); }).observe(stage);
  }

  // ---------- light ----------
  function placeLight() {
    const r = current ? current.radius : 1;
    const c = controls.target;
    sun.position.set(
      c.x + Math.cos(elev) * Math.sin(azim) * r * 4,
      c.y + Math.sin(elev) * r * 4,
      c.z + Math.cos(elev) * Math.cos(azim) * r * 4);
    sun.target.position.copy(c);
    // rim sits opposite the key, a bit lower
    rim.position.set(
      c.x - Math.cos(0.45) * Math.sin(azim) * r * 4,
      c.y + Math.sin(0.45) * r * 4,
      c.z - Math.cos(0.45) * Math.cos(azim) * r * 4);
    rim.target.position.copy(c);
    under.position.set(c.x, c.y - r * 4, c.z + r * 1.2);
    under.target.position.copy(c);
    lightIn.value = Math.round(((azim % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2) / Math.PI * 180);
    request();
  }
  lightIn.addEventListener('input', () => { azim = lightIn.value / 180 * Math.PI; placeLight(); });

  // Shift + drag (or two-finger twist on touch is skipped) moves the light
  let lightDrag = null;
  canvas.addEventListener('pointerdown', (e) => {
    if (!e.shiftKey) return;
    e.preventDefault(); e.stopImmediatePropagation();
    lightDrag = { x: e.clientX, y: e.clientY, a: azim, el: elev };
    canvas.setPointerCapture(e.pointerId);
  }, { capture: true });
  canvas.addEventListener('pointermove', (e) => {
    if (!lightDrag) return;
    e.stopImmediatePropagation();
    azim = lightDrag.a + (e.clientX - lightDrag.x) * 0.01;
    elev = THREE.MathUtils.clamp(lightDrag.el - (e.clientY - lightDrag.y) * 0.01, 0.08, 1.5);
    placeLight();
  }, { capture: true });
  const endDrag = (e) => { if (lightDrag) { e.stopImmediatePropagation(); lightDrag = null; } };
  canvas.addEventListener('pointerup', endDrag, { capture: true });
  canvas.addEventListener('pointercancel', endDrag, { capture: true });

  // ---------- modes ----------
  function applyMode(m) {
    if (current && !current.avail[m]) m = 'lit';
    mode = m;
    modeBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === m)));
    if (!current) return;
    for (const o of current.meshes) {
      o.mesh.material = o.mats[m] || o.mats.lit;
      o.wire.visible = m === 'wire';
    }
    request();
  }
  modeBtns.forEach(b => b.addEventListener('click', () => applyMode(b.dataset.mode)));
  root.addEventListener('keydown', (e) => {
    if (e.target.matches('input')) return;
    const i = parseInt(e.key, 10);
    if (i >= 1 && i <= modeBtns.length && !modeBtns[i - 1].disabled) applyMode(modeBtns[i - 1].dataset.mode);
  });

  function prepare(gltf, bytes, rot) {
    const group = gltf.scene;
    const meshes = [];
    const avail = { lit: true, albedo: false, normal: true, rough: false, metal: false, ao: false, clay: true, wire: true };
    let tris = 0, verts = 0, texMax = 0, texMaxH = 0;
    const texSeen = new Set();
    const found = [];
    group.traverse((o) => { if (o.isMesh) found.push(o); });
    found.forEach((o) => {
      const g = o.geometry;
      verts += g.attributes.position.count;
      tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
      const src = o.material;
      for (const k of ['map', 'normalMap', 'roughnessMap', 'aoMap', 'metalnessMap']) {
        const t = src[k];
        if (t && t.image && !texSeen.has(t)) { texSeen.add(t); if ((t.image.width || 0) > texMax) { texMax = t.image.width; texMaxH = t.image.height || 0; } }
      }
      const mats = { lit: src, clay: makeClay(src), wire: wireBase };
      if (src.map) { mats.albedo = new THREE.MeshBasicMaterial({ map: src.map, color: src.color }); avail.albedo = true; }
      mats.normal = src.normalMap ? chanMat(src.normalMap, null, true) : meshNormals;
      if (src.roughnessMap) { mats.rough = chanMat(src.roughnessMap, new THREE.Vector4(0, 1, 0, 0)); avail.rough = true; }
      if (src.metalnessMap) { mats.metal = chanMat(src.metalnessMap, new THREE.Vector4(0, 0, 1, 0)); avail.metal = true; }
      if (src.aoMap) { mats.ao = chanMat(src.aoMap, new THREE.Vector4(1, 0, 0, 0)); avail.ao = true; }
      const wire = new THREE.Mesh(g, wireLine);
      wire.visible = false;
      o.add(wire);
      meshes.push({ mesh: o, mats, wire });
    });

    // optional default turn, then center on the origin and frame the camera
    group.rotation.y = THREE.MathUtils.degToRad(rot || 0);
    group.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(group);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    group.position.sub(new THREE.Vector3(center.x, box.min.y, center.z));
    const radius = size.length() / 2 || 1;
    return {
      group, meshes, radius, avail, height: size.y,
      stats: { tris: Math.round(tris), verts, texMax, texMaxH, bytes, normalFromMesh: !meshes.some(m => m.mats.normal !== meshNormals) },
    };
  }

  function frameModel(m) {
    controls.target.set(0, m.height * 0.45, 0);
    let d = m.radius / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) * 1.05;
    if (camera.aspect < 1) d /= Math.pow(camera.aspect, 0.6);
    camera.position.set(d * 0.62, m.height * 0.45 + d * 0.32, d * 0.72);
    camera.near = m.radius / 100; camera.far = m.radius * 40;
    camera.updateProjectionMatrix();
    controls.minDistance = m.radius * 0.6;
    controls.maxDistance = m.radius * 6;
    controls.update();
  }

  const fmt = (n) => Math.round(n).toLocaleString('en-US');
  const mb = (b) => b ? (b / 1048576).toFixed(2) + ' MB' : '';

  function showInfo(btn, m) {
    titleEl.textContent = btn.querySelector('b').textContent;
    const s = m.stats;
    const parts = [`${fmt(s.tris)} tris`, `${fmt(+btn.dataset.verts || s.verts)} verts`];  // verts as Blender counts them (unique positions), measured at build time
    if (s.texMax) parts.push(`${s.texMaxH ? s.texMax + ' × ' + s.texMaxH : s.texMax + ' px'} textures`);
    if (s.bytes) parts.push(mb(s.bytes));
    const extra = (btn.dataset.meta || '').split('|').filter(Boolean);
    statsEl.innerHTML = '';
    [...extra, ...parts].forEach(t => { const li = document.createElement('li'); li.textContent = t; statsEl.appendChild(li); });
    dlEl.href = btn.dataset.src;
    dlEl.setAttribute('download', btn.dataset.src.split('?')[0].split('/').pop());
    dlEl.textContent = s.bytes ? `Download .glb (${mb(s.bytes)})` : 'Download .glb';
    dlEl.hidden = false;
    if (btn.dataset.href) { linkEl.href = btn.dataset.href; linkEl.hidden = false; } else linkEl.hidden = true;
    modeBtns.forEach(b => {
      const ok = m.avail[b.dataset.mode];
      b.disabled = !ok;
      b.title = ok ? '' : 'This scan has no such map';
    });
    const nb = modeBtns.find(b => b.dataset.mode === 'normal');
    if (nb) nb.querySelector('span').textContent = s.normalFromMesh ? 'Mesh normals' : 'Normal';
  }

  async function select(btn) {
    const my = ++token;
    items.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    loadEl.hidden = false; loadBar.style.width = '0%'; loadTxt.textContent = 'Loading scan';
    root.classList.add('sv-busy');
    try {
      let m = cache.get(btn.dataset.src);
      if (!m) {
        let total = 0;
        const gltf = await loader.loadAsync(btn.dataset.src, (ev) => {
          if (my !== token) return;
          if (ev.total) { total = ev.total; loadBar.style.width = (ev.loaded / ev.total * 100).toFixed(1) + '%'; loadTxt.textContent = `Loading scan, ${mb(ev.loaded)} of ${mb(ev.total)}`; }
          else loadTxt.textContent = `Loading scan, ${mb(ev.loaded)}`;
        });
        m = prepare(gltf, total, parseFloat(btn.dataset.rot));
        cache.set(btn.dataset.src, m);
      }
      if (my !== token) return;
      if (current) scene.remove(current.group);
      current = m;
      scene.add(m.group);
      frameModel(m);
      placeLight();
      showInfo(btn, m);
      applyMode(mode);
      loadEl.hidden = true;
      root.classList.add('sv-live');
    } catch (err) {
      if (my !== token) return;
      loadTxt.textContent = 'This scan could not load. Try again or open the project page.';
      loadBar.style.width = '0%';
      console.error(err);
    } finally {
      if (my === token) root.classList.remove('sv-busy');
      request();
    }
  }

  // ---------- reset and fullscreen ----------
  root.querySelector('.sv-reset').addEventListener('click', () => {
    if (!current) return;
    azim = AZ0; elev = EL0;
    frameModel(current); placeLight();
  });
  const fsBtn = root.querySelector('.sv-fs');
  if (stage.requestFullscreen) {
    fsBtn.addEventListener('click', () => {
      if (document.fullscreenElement) document.exitFullscreen(); else stage.requestFullscreen();
    });
    document.addEventListener('fullscreenchange', () => {
      fsBtn.textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen';
    });
  } else fsBtn.hidden = true;

  // free GPU memory when the visitor leaves; rebuild if the page comes back from the back/forward cache
  addEventListener('pagehide', () => {
    for (const m of cache.values()) m.group.traverse((o) => {
      if (!o.isMesh) return;
      o.geometry.dispose();
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      mats.forEach((mt) => { for (const k in mt) if (mt[k] && mt[k].isTexture) mt[k].dispose(); mt.dispose(); });
    });
    cache.clear();
    renderer.dispose();
    renderer.forceContextLoss();
  });
  addEventListener('pageshow', (e) => { if (e.persisted) location.reload(); });

  // ?tune in the address: light sliders (key, fill, rim, under) with the values printed to copy
  if (/[?&]tune\b/.test(location.search)) {
    const box = document.createElement('div');
    box.className = 'sv-tune';
    const sl = (n, max) => `<label>${n} <input type="range" min="0" max="${max}" step="0.05"></label>`;
    box.innerHTML = sl('Key', 8) + sl('Fill', 2) + sl('Rim', 5) + sl('Under', 6) + '<output></output>';
    const ins = [...box.querySelectorAll('input')];
    const [k, f, rm, u] = ins;
    const out = box.querySelector('output');
    k.value = LIGHT.key; f.value = LIGHT.fill; rm.value = LIGHT.rim; u.value = LIGHT.under;
    const txt = () => `key ${(+k.value).toFixed(2)}, fill ${(+f.value).toFixed(2)}, rim ${(+rm.value).toFixed(2)}, under ${(+u.value).toFixed(2)}`;
    const upd = () => {
      sun.intensity = +k.value; scene.environmentIntensity = +f.value; rim.intensity = +rm.value; under.intensity = +u.value;
      out.textContent = txt(); request();
    };
    ins.forEach((i) => i.addEventListener('input', upd));
    out.textContent = txt();
    stage.appendChild(box);
  }

  root.classList.add('sv-ready');
  return { select };
}
