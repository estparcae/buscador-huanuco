// Explorador inmersivo del Buscador de Huánuco.
// Dos escenas en un solo lienzo:
//  · Constelación: cada registro del corpus es una luz; en el centro, QU1001 (Huánuco 1549).
//    Distancia al centro = 1 − puntaje de la firma (más cerca, más parecido); sector = procedencia;
//    altura = tamaño (cuerdas); color = color dominante de sus cuerdas; hilos = superan a sus mezclas.
//  · Quipu: reconstrucción física desde la edición Large de Open Quipu (largo de cada cuerda, posición de
//    cada nudo en cm, torsión S/Z, fibra, terminación, lado de amarre). Grosor, curvatura y vaivén son convenciones.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fmt = (x, d = 3) => (x == null ? "—" : Number(x).toFixed(d).replace(".", ","));
const cm = (x) => (x == null ? "—" : fmt(x, x % 1 ? 1 : 0) + " cm");
const RM = matchMedia("(prefers-reduced-motion: reduce)");
const SRGB = THREE.SRGBColorSpace;

const ROLE_COLORS = { 1: "#c0392b", 2: "#d68910", 3: "#1f77b4", 4: "#17a589", 6: "#8e44ad", 7: "#5d7a99" };
const ROLE_ORDER = [1, 2, 3, 4, 6, 7];
// Veredicto del loop de investigación (FINDINGS.md F14, F18).
const FINAL = { KH0494: "candidato condicional", KH0008: "candidato condicional (color)", KH0480: "candidato condicional", KH0131: "candidato condicional (pequeño)" };
const FIBER = { A: "alpaca", L: "llama", CN: "algodón", W: "lana de oveja", V: "fibra vegetal", CL: "camélido (llama o alpaca)", CC: "algodón y camélido", CW: "algodón y lana", H: "cabello humano", AH: "pelo animal" };
const TERM = { B: "rota", C: "cortada", R: "deshilachada", K: "anudada", D: "doblada", TT: "con canutito" };
const BEGIN = { B: "rota", D: "doblada", K: "anudada", NB: "atado de aguja", WB: "barra de madera", T: "torcida", TL: "borla", R: "deshilachada" };
const LONG = ["L", "LL", "BL", "SP"];

let DATA, MODEL, current = null, view = "cosmos";
let filter = "validados";
let renderer, camera, controls, composer, renderPass, bloomPass, envTex;
const motion = () => $("#tg-motion").checked && !RM.matches;
let needsRender = true;
const req = () => { needsRender = true; };

// ---------------------------------------------------------------- utilidades
function hash(s, seed = 0) {
  let h = 2166136261 ^ seed;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
}
function rgbOf(code) {
  const c = code && DATA.colors[code];
  return c ? new THREE.Color().setRGB(c[0], c[1], c[2], SRGB) : null;
}
const famOf = (code) => (code && DATA.families[code]) || "sin color";
const colorText = (c) => (c.cp ? `${c.cp} (${(c.c || []).map(famOf).join(" + ") || "sin color"})` : "sin color registrado");
const nameOf = (r) => r.kh || r.qu;
const isValid = (r) => r.m && r.m.p != null && r.m.p < 0.05 && r.k !== "QU1001";
const byKey = (k) => DATA.records.find((r) => r.kh === k || r.qu === k || r.k === k);
function ease(k) { return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; }

// Tween genérico de cámara y destino.
let tween = null;
function flyCamera(pos, target, dur = 1100, done) {
  if (RM.matches || dur === 0) { camera.position.copy(pos); controls.target.copy(target); controls.update(); tween = null; req(); done && done(); return; }
  tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: pos.clone(), t1: target.clone(), start: performance.now(), dur, done };
}
function stepTween(now) {
  const k = Math.min(1, (now - tween.start) / tween.dur), e = ease(k);
  camera.position.lerpVectors(tween.p0, tween.p1, e);
  controls.target.lerpVectors(tween.t0, tween.t1, e);
  if (k >= 1) { const d = tween.done; tween = null; d && d(); }
  req();
}

// ---------------------------------------------------------------- motor
const cosmos = { scene: null, points: null, data: [], threads: null, center: null, rings: [], labels: [] };
const quipu = { scene: null, group: null, entries: [], pick: null, clip: new THREE.Plane(new THREE.Vector3(0, 1, 0), 2), grow: 0, growTo: 0, labels: [], hover: null, sel: null, frame: null };
const U = { uTime: { value: 0 }, uSway: { value: 1 } };

function initEngine() {
  const host = $("#stage");
  renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.outputColorSpace = SRGB;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.localClippingEnabled = true;
  host.appendChild(renderer.domElement);
  const cv = renderer.domElement;
  cv.tabIndex = 0;
  cv.setAttribute("role", "application");
  cv.setAttribute("aria-roledescription", "visor 3D");
  cv.setAttribute("aria-label", "Constelación de quipus. Usa la lista para elegir un registro. En un quipu: flechas izquierda y derecha recorren las cuerdas; Enter acerca la cuerda; Escape vuelve a la constelación.");
  envTex = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;

  camera = new THREE.PerspectiveCamera(38, 1, 0.1, 6000);
  controls = new OrbitControls(camera, cv);
  controls.enableDamping = !RM.matches;
  controls.dampingFactor = 0.07;
  controls.addEventListener("change", req);
  controls.addEventListener("start", () => { controls.autoRotate = false; tween = null; });

  cosmos.scene = new THREE.Scene();
  cosmos.scene.background = new THREE.Color(0x05060a);
  cosmos.scene.fog = new THREE.FogExp2(0x05060a, 0.0042);
  quipu.scene = new THREE.Scene();
  quipu.scene.background = new THREE.Color(0x07070a);
  quipu.scene.environment = envTex;
  quipu.scene.environmentIntensity = 0.28;

  composer = new EffectComposer(renderer);
  renderPass = new RenderPass(cosmos.scene, camera);
  composer.addPass(renderPass);
  bloomPass = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.95, 0.55, 0.12);
  composer.addPass(bloomPass);
  composer.addPass(new OutputPass());

  const resize = () => {
    const w = host.clientWidth, h = host.clientHeight;
    renderer.setSize(w, h, false);
    composer.setSize(w, h);
    camera.aspect = w / Math.max(1, h);
    camera.updateProjectionMatrix();
    if (cosmos.points) cosmos.points.material.uniforms.uScale.value = h * 0.5 * renderer.getPixelRatio();
    req();
  };
  new ResizeObserver(resize).observe(host);
  resize();

  cv.addEventListener("pointermove", onPointer);
  cv.addEventListener("pointerleave", () => { $("#tip").hidden = true; setHover(null); });
  cv.addEventListener("click", onClick);
  cv.addEventListener("keydown", onKey);

  let last = performance.now();
  (function loop(now) {
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (tween) stepTween(now);
    const moving = motion();
    if (moving) { U.uTime.value += dt; if (view === "cosmos" && cosmos.points) cosmos.points.material.uniforms.uTime.value = U.uTime.value; needsRender = true; }
    if (view === "quipu" && quipu.grow < quipu.growTo) {
      quipu.grow = RM.matches ? quipu.growTo : Math.min(quipu.growTo, quipu.grow + dt * Math.max(30, quipu.growTo * 0.9));
      quipu.clip.constant = quipu.grow; needsRender = true;
    }
    const moved = controls.update();
    if (moved || needsRender) { needsRender = false; draw(); }
  })(last);
}
function draw() {
  composer.render();
  placeLabels();
}

// ---------------------------------------------------------------- constelación
function dominantColor(rec) {
  const n = {};
  rec.cords.forEach((c) => { const k = c.c && c.c[0]; if (k) n[k] = (n[k] || 0) + 1; });
  const top = Object.entries(n).sort((a, b) => b[1] - a[1])[0];
  return top ? top[0] : null;
}
function spriteTexture() {
  const s = 128, cv = document.createElement("canvas"); cv.width = cv.height = s;
  const ctx = cv.getContext("2d"), g = ctx.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.12, "rgba(255,255,255,.95)"); g.addColorStop(0.28, "rgba(255,255,255,.35)");
  g.addColorStop(0.6, "rgba(255,255,255,.06)"); g.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, s, s);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = SRGB; return t;
}
function textSprite(text, color = "#6f7888", px = 34) {
  const cv = document.createElement("canvas"), ctx = cv.getContext("2d");
  ctx.font = `500 ${px}px "IBM Plex Mono", monospace`;
  const w = Math.ceil(ctx.measureText(text).width) + 16; cv.width = w; cv.height = px + 16;
  ctx.font = `500 ${px}px "IBM Plex Mono", monospace`; ctx.fillStyle = color; ctx.textBaseline = "middle"; ctx.fillText(text, 8, cv.height / 2);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = SRGB;
  // Tamaño fijo en pantalla: legible de lejos y sin crecer de cerca.
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false, sizeAttenuation: false, opacity: 0.85 }));
  sp.scale.set((w / cv.height) * 0.024, 0.024, 1);
  return sp;
}

function buildCosmos() {
  const S = cosmos.scene;
  const recs = DATA.records;
  const ev = recs.filter((r) => r.m && r.k !== "QU1001");
  const smin = Math.min(...ev.map((r) => r.m.score)), smax = Math.max(...ev.map((r) => r.m.score));
  cosmos.radiusOf = (score) => 7 + (1 - (score - smin) / (smax - smin)) * 44;
  // Sectores por procedencia, ordenados por cantidad de registros (las grandes, repartidas alrededor).
  const provCount = {};
  recs.forEach((r) => { const p = r.prov || "—"; provCount[p] = (provCount[p] || 0) + 1; });
  const provs = Object.keys(provCount).sort((a, b) => provCount[b] - provCount[a] || a.localeCompare(b));
  const provAngle = {};
  provs.forEach((p, i) => { provAngle[p] = i * 2.39996323; }); // ángulo áureo: sectores bien repartidos

  const N = recs.length;
  const pos = new Float32Array(N * 3), col = new Float32Array(N * 3), size = new Float32Array(N), kind = new Float32Array(N), vis = new Float32Array(N);
  cosmos.data = recs.map((r, i) => {
    let p;
    if (r.k === "QU1001") p = new THREE.Vector3(0, 0, 0);
    else {
      const a = provAngle[r.prov || "—"] + (hash(r.k, 1) - 0.5) * 0.55;
      const rad = r.m ? cosmos.radiusOf(r.m.score) + (hash(r.k, 2) - 0.5) * 1.5 : 60 + hash(r.k, 3) * 26;
      const n1 = r.cords.length;
      const y = (Math.log2(n1 + 1) - 5.5) * 2.6 + (hash(r.k, 4) - 0.5) * 3 * (r.m ? 1 : 2);
      p = new THREE.Vector3(Math.cos(a) * rad, y, Math.sin(a) * rad);
    }
    pos.set([p.x, p.y, p.z], i * 3);
    const code = dominantColor(r);
    let c = rgbOf(code) || new THREE.Color(0.7, 0.68, 0.62);
    const hsl = {}; c.getHSL(hsl);
    c.setHSL(hsl.h, Math.min(1, hsl.s * 1.25 + 0.08), Math.max(0.5, Math.min(0.78, hsl.l + 0.25)));
    const fin = !!FINAL[r.kh], val = isValid(r);
    let k = r.k === "QU1001" ? 4 : fin ? 3 : val ? 2 : r.m ? 1 : 0;
    if (r.k === "QU1001") c = new THREE.Color("#ff5d86");
    if (k === 0) c.multiplyScalar(0.55);
    col.set([c.r, c.g, c.b], i * 3);
    size[i] = [1.5, 2.3, 3.6, 4.6, 6.5][k] * (0.85 + Math.min(0.5, Math.log10(r.cords.length + 1) * 0.15));
    kind[i] = k; vis[i] = 1;
    return { rec: r, pos: p, color: c, kind: k };
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  geo.setAttribute("size", new THREE.BufferAttribute(size, 1));
  geo.setAttribute("kind", new THREE.BufferAttribute(kind, 1));
  geo.setAttribute("vis", new THREE.BufferAttribute(vis, 1));
  const mat = new THREE.ShaderMaterial({
    uniforms: { uTex: { value: spriteTexture() }, uTime: { value: 0 }, uScale: { value: 400 }, uHover: { value: -1 }, uSel: { value: -1 } },
    vertexShader: `
      attribute float size; attribute float kind; attribute float vis; attribute vec3 color;
      uniform float uTime, uScale, uHover, uSel; varying vec3 vC; varying float vA;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        float id = float(gl_VertexID);
        float tw = kind >= 2.0 ? 1.0 + 0.18 * sin(uTime * 2.2 + position.x * 0.7 + position.z) : 1.0;
        float hi = (abs(id - uHover) < 0.5 || abs(id - uSel) < 0.5) ? 1.9 : 1.0;
        gl_PointSize = size * tw * hi * uScale / -mv.z;
        gl_Position = projectionMatrix * mv;
        vC = color * (hi > 1.0 ? 1.4 : 1.0); vA = mix(0.12, 1.0, vis);
      }`,
    fragmentShader: `
      uniform sampler2D uTex; varying vec3 vC; varying float vA;
      void main() { vec4 t = texture2D(uTex, gl_PointCoord); gl_FragColor = vec4(vC * t.rgb, t.a * vA); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  });
  mat.uniforms.uScale.value = $("#stage").clientHeight * 0.5 * renderer.getPixelRatio();
  cosmos.points = new THREE.Points(geo, mat);
  S.add(cosmos.points);

  // Hilos: de Huánuco a cada registro que supera a sus mezclas.
  const tp = [], tc = [];
  const accent = new THREE.Color("#ff5d86");
  cosmos.data.forEach((d) => {
    if (d.kind < 2 || d.kind === 4) return;
    const p = d.pos, ctrl = p.clone().multiplyScalar(0.45).add(new THREE.Vector3(0, 10 + p.length() * 0.15, 0));
    const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, 0, 0), ctrl, p);
    const pts = curve.getPoints(40), strong = d.kind === 3 ? 1 : 0.45;
    for (let i = 0; i < pts.length - 1; i++) {
      tp.push(pts[i].x, pts[i].y, pts[i].z, pts[i + 1].x, pts[i + 1].y, pts[i + 1].z);
      for (const t of [i / 40, (i + 1) / 40]) { const c = accent.clone().lerp(d.color, t).multiplyScalar(strong * (0.35 + 0.65 * Math.sin(Math.PI * t))); tc.push(c.r, c.g, c.b); }
    }
  });
  const tg = new THREE.BufferGeometry();
  tg.setAttribute("position", new THREE.Float32BufferAttribute(tp, 3));
  tg.setAttribute("color", new THREE.Float32BufferAttribute(tc, 3));
  cosmos.threads = new THREE.LineSegments(tg, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
  S.add(cosmos.threads);

  // Anillos de puntaje.
  const ringMat = new THREE.LineBasicMaterial({ color: 0x2a3142, transparent: true, opacity: 0.85 });
  [0.7, 0.6, 0.5, 0.4].forEach((s) => {
    if (s < smin || s > smax) return;
    const r = cosmos.radiusOf(s), pts = [];
    for (let i = 0; i <= 160; i++) { const a = (i / 160) * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r)); }
    S.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), ringMat));
    const lab = textSprite("puntaje " + fmt(s, 1)); lab.position.set(r * 0.7071, 0.8, r * 0.7071); S.add(lab);
  });
  const outer = []; for (let i = 0; i <= 200; i++) { const a = (i / 200) * Math.PI * 2; outer.push(new THREE.Vector3(Math.cos(a) * 57, 0, Math.sin(a) * 57)); }
  S.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(outer), new THREE.LineDashedMaterial({ color: 0x1c2230, dashSize: 1.2, gapSize: 1.4 })).computeLineDistances());
  const nl = textSprite("no evaluados"); nl.position.set(-57 * 0.7071, 0.8, -57 * 0.7071); S.add(nl);

  // Núcleo de Huánuco: un pequeño quipu girando dentro del destello.
  const core = new THREE.Group();
  const cm1 = new THREE.MeshBasicMaterial({ color: 0xb8506a, toneMapped: false });
  core.add(new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 4.4, 8).rotateZ(Math.PI / 2), cm1));
  MODEL.cords.forEach((c, i) => {
    const x = -2 + (i / (MODEL.cords.length - 1)) * 4, len = 1.2 + (c.v || 0) / 400;
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, len, 5), new THREE.MeshBasicMaterial({ color: (rgbOf(c.c && c.c[0]) || new THREE.Color(1, 1, 1)).clone().lerp(new THREE.Color(1, 0.6, 0.7), 0.3).multiplyScalar(0.55), toneMapped: false }));
    m.position.set(x, -len / 2, 0); core.add(m);
  });
  core.position.y = 1.2;
  cosmos.center = core; S.add(core);

  // Polvo de estrellas.
  const sp = [], sn = 2200;
  for (let i = 0; i < sn; i++) {
    const u = Math.random() * 2 - 1, a = Math.random() * Math.PI * 2, r = 380 + Math.random() * 500;
    sp.push(Math.sqrt(1 - u * u) * Math.cos(a) * r, u * r * 0.6, Math.sqrt(1 - u * u) * Math.sin(a) * r);
  }
  const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.Float32BufferAttribute(sp, 3));
  S.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: 0x6b7286, size: 1.4, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.7 })));

  // Etiquetas HTML: modelo y finalistas.
  cosmos.labels = cosmos.data.filter((d) => d.kind >= 3).map((d) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "lab " + (d.kind === 4 ? "model" : "fin");
    b.innerHTML = d.kind === 4 ? `<b>QU1001 · Huánuco 1549</b><small>la ficha modelo</small>` : `<b>${esc(nameOf(d.rec))}</b><small>${esc(d.rec.prov || "sin procedencia")}</small>`;
    b.addEventListener("click", () => openRecord(d.rec));
    $("#labels").appendChild(b);
    return { el: b, pos: d.pos.clone().add(new THREE.Vector3(0, d.kind === 4 ? 3.2 : 1.6, 0)), scene: "cosmos" };
  });
}
function applyFilter() {
  const vis = cosmos.points.geometry.attributes.vis;
  cosmos.data.forEach((d, i) => {
    const r = d.rec;
    vis.array[i] = r.k === "QU1001" || filter === "todos" || (filter === "evaluados" && r.m) || (filter === "validados" && isValid(r)) ? 1 : 0;
  });
  vis.needsUpdate = true; req();
}
const COSMOS_HOME = { pos: new THREE.Vector3(8, 44, 86), target: new THREE.Vector3(0, -4, 0) };

// ---------------------------------------------------------------- quipu: geometría física
// Unidades: centímetros. Una cuerda es un tubo de dos cabos: la sección tiene dos lóbulos que giran a lo largo
// del eje según la torsión (S o Z). Los colores de una cuerda de dos colores (p. ej. W:KB) van uno en cada cabo.
const TAU = Math.PI * 2;
const PITCH = 0.9, CORD_R = 0.15, PC_R = 0.32, STEP = 0.66;
class Acc {
  constructor() { this.pos = []; this.col = []; this.uv = []; this.idx = []; this.n = 0; }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(this.col, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.idx);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    return g;
  }
}
const _P = new THREE.Vector3(), _n = new THREE.Vector3();
function plyTube(acc, curve, len, R, cols, handed, q) {
  const N = Math.max(3, Math.ceil(len * q.seg)), M = q.radial;
  const fr = curve.computeFrenetFrames(N, false), base = acc.n, nc = cols.length;
  for (let i = 0; i <= N; i++) {
    const u = i / N, s = u * len;
    curve.getPointAt(u, _P);
    const Nn = fr.normals[i], Bn = fr.binormals[i], ph = handed * 2 * Math.PI * s / PITCH;
    for (let j = 0; j <= M; j++) {
      const th = (j / M) * Math.PI * 2, cs = -Math.cos(th), sn = Math.sin(th), d = th - ph;
      const lobe = Math.cos(2 * d), r = R * (1 + q.lobes * lobe);
      _n.set(cs * Nn.x + sn * Bn.x, cs * Nn.y + sn * Bn.y, cs * Nn.z + sn * Bn.z);
      acc.pos.push(_P.x + _n.x * r, _P.y + _n.y * r, _P.z + _n.z * r);
      let ci = 0;
      if (nc === 2) ci = Math.cos(d) >= 0 ? 0 : 1;
      else if (nc > 2) { const a = ((d % TAU) + TAU) % TAU; ci = Math.floor((a / TAU) * nc) % nc; }
      const c = cols[ci];
      const ao = q.lobes ? 0.72 + 0.28 * (lobe * 0.5 + 0.5) : 1;
      acc.col.push(c.r * ao, c.g * ao, c.b * ao);
      acc.uv.push(s / 2.2, j / M);
    }
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) {
    const a = base + i * (M + 1) + j, b = a + M + 1;
    acc.idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  acc.n += (N + 1) * (M + 1);
}
// Mapa de normales de fibra: estrías finas a lo largo del hilo.
function fiberNormal() {
  const W = 256, H = 64, cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d"), img = ctx.createImageData(W, H);
  const hgt = new Float32Array(W * H);
  for (let y = 0; y < H; y++) { const ph = Math.random() * 6.28, f = 0.4 + Math.random() * 0.6; for (let x = 0; x < W; x++) hgt[y * W + x] = Math.sin(x * 0.05 * f + ph) * 0.4 + (Math.random() - 0.5) * 0.35; }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const h = (xx, yy) => hgt[((yy + H) % H) * W + ((xx + W) % W)];
    const dx = (h(x + 1, y) - h(x - 1, y)) * 0.6, dy = (h(x, y + 1) - h(x, y - 1)) * 1.4;
    const l = Math.hypot(dx, dy, 1), i = (y * W + x) * 4;
    img.data[i] = (-dx / l * 0.5 + 0.5) * 255; img.data[i + 1] = (-dy / l * 0.5 + 0.5) * 255; img.data[i + 2] = (1 / l * 0.5 + 0.5) * 255; img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
let FIBER_TEX = null;
// Vaivén: las cuerdas se mecen desde su amarre; más amplitud cuanto más abajo.
function withSway(m) {
  m.clippingPlanes = [quipu.clip];
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = U.uTime; sh.uniforms.uSway = U.uSway;
    sh.vertexShader = "uniform float uTime; uniform float uSway;\n" + sh.vertexShader.replace("#include <project_vertex>", `
      vec4 mvPosition = vec4( transformed, 1.0 );
      #ifdef USE_INSTANCING
        mvPosition = instanceMatrix * mvPosition;
      #endif
      float dep = max(0.0, -mvPosition.y) / 30.0;
      float amp = uSway * 0.32 * dep * dep;
      mvPosition.x += sin(uTime * 0.9 + mvPosition.x * 0.21) * amp;
      mvPosition.z += cos(uTime * 0.7 + mvPosition.x * 0.33) * amp * 0.7;
      mvPosition = modelViewMatrix * mvPosition;
      gl_Position = projectionMatrix * mvPosition;`);
  };
  m.customProgramCacheKey = () => "sway";
  return m;
}
function fiberMaterial(kind, ghost = false) {
  FIBER_TEX ||= fiberNormal();
  const camelid = kind === "camelid";
  const m = new THREE.MeshPhysicalMaterial({
    vertexColors: true, roughness: camelid ? 0.72 : 0.9, metalness: 0, sheen: camelid ? 0.95 : 0.45, sheenRoughness: camelid ? 0.45 : 0.8,
    sheenColor: new THREE.Color(camelid ? 0xfff0dc : 0xffffff), normalMap: FIBER_TEX, normalScale: new THREE.Vector2(0.45, 0.45),
    transparent: ghost, opacity: ghost ? 0.3 : 1, depthWrite: !ghost,
  });
  return withSway(m);
}
const fiberKind = (fb) => (["A", "L", "CL", "AH", "W", "H"].includes(fb) ? "camelid" : "cotton");

// Glifos de nudo (geometrías con eje en Y; una InstancedMesh por tipo).
const KG = {};
function knotGeos() {
  if (KG.simple) return KG;
  KG.simple = new THREE.TorusKnotGeometry(0.2, 0.095, 72, 8, 2, 3).rotateX(Math.PI / 2).scale(1, 1.25, 1);
  KG.eight = new THREE.TorusKnotGeometry(0.2, 0.085, 90, 8, 3, 2).rotateX(Math.PI / 2).scale(1, 1.6, 1);
  KG.end = new THREE.TorusKnotGeometry(0.17, 0.09, 64, 8, 2, 3).rotateX(Math.PI / 2);
  KG.loop = new THREE.TorusGeometry(PC_R + 0.12, 0.1, 8, 20).rotateY(Math.PI / 2);
  KG.mark = new THREE.PlaneGeometry(1, 1);
  return KG;
}
class Helix extends THREE.Curve {
  constructor(turns) { super(); this.t = turns; }
  getPoint(u, out = new THREE.Vector3()) { const a = u * this.t * Math.PI * 2; return out.set(Math.cos(a) * 0.23, (u - 0.5) * this.t * 0.24, Math.sin(a) * 0.23); }
}
function longGeo(n) { const k = "long" + n; return (KG[k] ||= new THREE.TubeGeometry(new Helix(n), n * 18, 0.085, 6, false)); }

// Curva de una cuerda colgante (o de una cuerda superior, que sube y se pliega hacia atrás).
function cordCurve(top, len, kind, seed, dir) {
  const b = (hash(seed, 7) - 0.5) * Math.min(2.4, len * 0.06), bz = (hash(seed, 8) - 0.5) * 1.1;
  if (kind === "top") return new THREE.CatmullRomCurve3([top, top.clone().add(new THREE.Vector3(b * 0.3, len * 0.45, -0.3)), top.clone().add(new THREE.Vector3(b, len * 0.8, -len * 0.35))]);
  if (kind === "sub") {
    const d0 = dir.clone().multiplyScalar(Math.min(2, len * 0.2));
    const a = top.clone().add(d0);
    return new THREE.CatmullRomCurve3([top, a, a.clone().add(new THREE.Vector3(b * 0.5 + d0.x * 0.4, -(len - d0.length()) * 0.5, bz * 0.5)), a.clone().add(new THREE.Vector3(b + d0.x * 0.5, -(len - d0.length()), bz))]);
  }
  return new THREE.CatmullRomCurve3([top, top.clone().add(new THREE.Vector3(b * 0.25, -len * 0.3, bz * 0.3)), top.clone().add(new THREE.Vector3(b * 0.7, -len * 0.66, bz * 0.7)), top.clone().add(new THREE.Vector3(b, -len, bz))]);
}
const DOWN = new THREE.Vector3(0, -1, 0);
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s3 = new THREE.Vector3(), _t = new THREE.Vector3();

// Nudos de una cuerda en su posición registrada (cm desde el amarre). Sin posición: por potencia decimal.
function placeKnots(K, cord, curve, len, color) {
  const at = (s, type, mirror, geoKey) => {
    const u = Math.max(0.02, Math.min(0.99, s / len));
    curve.getPointAt(u, _P); curve.getTangentAt(u, _t);
    _q.setFromUnitVectors(DOWN, _t.normalize());
    (K[geoKey || type] ||= []).push([new THREE.Matrix4().compose(_P.clone(), _q.clone(), new THREE.Vector3(mirror ? -1 : 1, 1, 1)), color]);
  };
  const stack = {};
  const slot = (key, base, size) => { const off = stack[key] || 0; stack[key] = off + size; return base + off + size / 2; };
  const kn = cord.kn || [];
  if (kn.length) {
    kn.forEach(([type, d, vt, turns, pos]) => {
      const isLong = LONG.includes(type), isEight = type === "E" || type === "EE";
      let n = isLong ? Math.max(2, Math.min(12, turns || vt || 2)) : 0;
      const size = isLong ? n * 0.24 + 0.15 : isEight ? 0.75 : 0.62;
      const power = isLong || isEight ? 0 : vt > 0 ? Math.round(Math.log10(vt)) : 0;
      const base = pos != null ? pos : len * (0.88 - power * 0.17);
      const s = slot(pos != null ? "p" + pos : "w" + power, base, size);
      if (isLong) at(s, "long", d === "Z", "long" + n);
      else at(s, isEight ? "eight" : "simple", d === "Z");
    });
    return "registrados";
  }
  if (cord.v == null || cord.v === 0) return null;
  String(Math.round(cord.v)).split("").reverse().map(Number).forEach((dg, power) => {
    if (!dg) return;
    const base = len * (0.88 - power * 0.17);
    if (power === 0) { if (dg === 1) at(slot("w0", base, 0.75), "eight", false); else at(slot("w0", base, dg * 0.24 + 0.15), "long", false, "long" + dg); }
    else for (let i = 0; i < dg; i++) at(slot("w" + power, base, 0.62), "simple", false);
  });
  return "desde el valor";
}

function labelTexture(text, bg, fg = "#fff") {
  const cv = document.createElement("canvas"), ctx = cv.getContext("2d");
  ctx.font = "700 44px Inter, sans-serif";
  const w = Math.max(60, Math.ceil(ctx.measureText(text).width) + 28); cv.width = w; cv.height = 60;
  ctx.font = "700 44px Inter, sans-serif"; ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(0, 0, w, 60, 14); ctx.fill();
  ctx.fillStyle = fg; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(text, w / 2, 33);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = SRGB;
  return { t, aspect: w / 60 };
}

// Construye un quipu. Devuelve { group, entries, xs, lo, hi, width, depth, stats }.
function buildQuipu(rec, yOff = 0) {
  const g = new THREE.Group();
  g.position.y = yOff;
  const known = rec.cords.map((c) => c.ln).filter(Boolean).sort((a, b) => a - b);
  const defLen = known.length ? known[Math.floor(known.length / 2)] : 28;
  const lenOf = (c, fb) => Math.max(1.5, Math.min(140, c.ln || fb));
  // Posición de amarre en la cuerda principal: paso fijo + separación registrada entre grupos.
  const xs = []; let x = 0, prev = null;
  rec.cords.forEach((c, i) => {
    if (prev !== null && c.g !== prev) { const sp = rec.cords[i - 1].sp; x += STEP + (sp == null ? 1.6 : Math.max(0.5, Math.min(10, sp))); }
    else if (i) x += STEP;
    xs.push(x); prev = c.g;
  });
  const width = Math.max(2, x);
  // Presupuesto de vértices: los quipus muy grandes pierden los lóbulos de los cabos pero no la forma.
  let total = 0;
  const walk = (c, fb) => { const l = lenOf(c, fb); total += l; (c.s || []).forEach((s) => walk(s, l * 0.7)); };
  rec.cords.forEach((c) => walk(c, defLen));
  const seg = Math.max(1.1, Math.min(7, 260000 / (total * 9)));
  const q = { seg, radial: seg >= 3 ? 8 : 6, lobes: seg >= 3 ? 0.2 : 0 };
  const sag = (xx) => -Math.sin(Math.PI * Math.min(1, Math.max(0, (xx + 4) / (width + 8)))) * Math.min(2.5, width * 0.015);

  const accs = { cotton: new Acc(), camelid: new Acc(), ghost: new Acc() };
  const K = {}; const loops = []; const fray = []; const marks = { q: [], z: [] };
  const entries = [];
  const stats = { len: 0, lenKnown: 0, fiber: {}, term: {}, knotsReg: 0, knotsVal: 0, maxLen: 0, missing: 0 };
  const pc = rec.pc || {};

  const addCord = (c, top, len, kind, depth, info, dir) => {
    const curve = cordCurve(top, len, kind, (rec.k || "") + ":" + info.path, dir);
    const handed = (c.tw || pc.tw || "S") === "Z" ? -1 : 1;
    const base = (c.c || []).map(rgbOf).filter(Boolean);
    const cols = base.length ? base : [new THREE.Color().setRGB(0.55, 0.53, 0.5, SRGB)];
    const ghost = c.v == null;
    const acc = ghost ? accs.ghost : accs[fiberKind(c.fb)];
    plyTube(acc, curve, len, depth ? CORD_R * 0.85 : CORD_R, cols, handed, q);
    const knotCol = cols[0].clone().multiplyScalar(0.8);
    const how = placeKnots(K, c, curve, len, knotCol);
    if (how === "registrados") stats.knotsReg++; else if (how) stats.knotsVal++;
    const end = curve.getPointAt(1);
    if (c.te === "K") { _q.setFromUnitVectors(DOWN, curve.getTangentAt(1).normalize()); (K.end ||= []).push([new THREE.Matrix4().compose(end.clone(), _q.clone(), new THREE.Vector3(1, 1, 1)), knotCol]); }
    if (c.te === "B" || c.te === "R") for (let i = 0; i < 6; i++) {
      const a = hash(info.path, 20 + i) * Math.PI * 2, l = 0.5 + hash(info.path, 30 + i) * (c.te === "R" ? 1.6 : 0.7);
      fray.push(end.x, end.y, end.z, end.x + Math.cos(a) * l * 0.35, end.y - l, end.z + Math.sin(a) * l * 0.35, cols[i % cols.length]);
    }
    if (ghost) marks.q.push(end.clone().add(new THREE.Vector3(0, -0.9, 0)));
    else if (c.v === 0) marks.z.push(end.clone().add(new THREE.Vector3(0, -0.9, 0)));
    entries.push({ cord: c, info, curve, len, top: top.clone(), end, lenKnown: !!c.ln, knots: how });
    stats.len += len; if (c.ln) stats.lenKnown++; stats.maxLen = Math.max(stats.maxLen, kind === "top" ? 0 : -(end.y));
    if (c.fb) stats.fiber[c.fb] = (stats.fiber[c.fb] || 0) + 1;
    if (c.te) stats.term[c.te] = (stats.term[c.te] || 0) + 1;
    if (ghost) stats.missing++;
    (c.s || []).forEach((s, j) => {
      if (depth >= 3) return;
      const ap = Math.min(len * 0.8, s.ap != null ? s.ap : 1.2 + j * 1.1);
      const at = curve.getPointAt(Math.max(0.01, ap / len));
      const sd = new THREE.Vector3(0.5 + 0.12 * j, -1, 0.25 * (j % 2 ? -1 : 1)).normalize();
      addCord(s, at, lenOf(s, len * 0.7), "sub", depth + 1, { ...info, sub: true, parent: c.o ?? info.idx + 1, path: info.path + "." + j }, sd);
    });
  };
  rec.cords.forEach((c, i) => {
    const up = c.cl === "T" || c.cl === "TPA";
    const z = c.at === "V" ? -0.22 : 0.22;
    const top = new THREE.Vector3(xs[i], sag(xs[i]) - (up ? -PC_R : PC_R), z);
    loops.push([xs[i], sag(xs[i]), (rgbOf(c.c && c.c[0]) || new THREE.Color(0.55, 0.53, 0.5)).clone().multiplyScalar(0.85)]);
    addCord(c, top, up ? lenOf(c, defLen) * 0.6 : lenOf(c, defLen), up ? "top" : "pend", 0, { idx: i, top: up, path: String(i) }, DOWN);
  });

  for (const [k, acc] of Object.entries(accs)) {
    if (!acc.n) continue;
    const mesh = new THREE.Mesh(acc.geometry(), fiberMaterial(k === "ghost" ? "cotton" : k, k === "ghost"));
    mesh.castShadow = k !== "ghost"; mesh.receiveShadow = true;
    if (k === "ghost") mesh.renderOrder = 2;
    g.add(mesh);
  }
  // Cuerda principal (más gruesa, con su propia torsión y fibra).
  const pcCol = rec.k === "QU1001" ? new THREE.Color().setRGB(0.55, 0.12, 0.2, SRGB)
    : fiberKind(pc.fb) === "camelid" ? new THREE.Color().setRGB(0.42, 0.3, 0.21, SRGB) : new THREE.Color().setRGB(0.78, 0.71, 0.58, SRGB);
  const extra = Math.max(4, ((pc.ln || 0) - width) / 2);
  const x0 = -Math.min(extra, 40), x1 = width + Math.min(extra, 40);
  const pcPts = []; for (let i = 0; i <= 24; i++) { const xx = x0 + (x1 - x0) * i / 24; pcPts.push(new THREE.Vector3(xx, sag(xx), 0)); }
  const pcCurve = new THREE.CatmullRomCurve3(pcPts), pacc = new Acc();
  plyTube(pacc, pcCurve, x1 - x0, pc.th ? Math.max(0.22, Math.min(0.6, pc.th / 2)) : PC_R, [pcCol, pcCol.clone().multiplyScalar(0.86)], pc.tw === "Z" ? -1 : 1, { seg: Math.min(6, Math.max(2, 4000 / (x1 - x0))), radial: 10, lobes: 0.22 });
  const pmesh = new THREE.Mesh(pacc.geometry(), fiberMaterial(fiberKind(pc.fb)));
  pmesh.castShadow = pmesh.receiveShadow = true; g.add(pmesh);
  if (pc.be === "K" || rec.k === "QU1001") (K.endP ||= []).push([new THREE.Matrix4().compose(new THREE.Vector3(x0, sag(x0), 0), new THREE.Quaternion().setFromUnitVectors(DOWN, new THREE.Vector3(1, 0, 0)), new THREE.Vector3(1.7, 1.7, 1.7)), pcCol]);
  if (pc.te === "K") (K.endP ||= []).push([new THREE.Matrix4().compose(new THREE.Vector3(x1, sag(x1), 0), new THREE.Quaternion().setFromUnitVectors(DOWN, new THREE.Vector3(-1, 0, 0)), new THREE.Vector3(1.7, 1.7, 1.7)), pcCol]);
  if (pc.be === "TL") for (let i = 0; i < 12; i++) { const a = hash(rec.k, 50 + i) * 6.28; fray.push(x0, sag(x0), 0, x0 - 0.5 + Math.cos(a) * 0.4, sag(x0) - 3 - hash(rec.k, 70 + i) * 4, Math.sin(a) * 0.4, pcCol); }

  // Nudos instanciados.
  const geos = knotGeos();
  FIBER_TEX ||= fiberNormal();
  const kmat = withSway(new THREE.MeshPhysicalMaterial({ roughness: 0.82, sheen: 0.6, sheenRoughness: 0.6, normalMap: FIBER_TEX, normalScale: new THREE.Vector2(0.35, 0.35), side: THREE.DoubleSide }));
  for (const [type, list] of Object.entries(K)) {
    if (!list.length) continue;
    const geo = type.startsWith("long") ? longGeo(Number(type.slice(4))) : type === "endP" ? geos.end : geos[type];
    const im = new THREE.InstancedMesh(geo, kmat, list.length);
    list.forEach(([m, c], i) => { im.setMatrixAt(i, m); im.setColorAt(i, c); });
    im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true;
    im.castShadow = true; im.computeBoundingSphere();
    g.add(im);
  }
  // Lazos de amarre alrededor de la cuerda principal.
  if (loops.length) {
    const im = new THREE.InstancedMesh(geos.loop, kmat, loops.length);
    loops.forEach(([lx, ly, c], i) => { im.setMatrixAt(i, _m4.makeTranslation(lx, ly, 0)); im.setColorAt(i, c); });
    im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; im.castShadow = true; im.computeBoundingSphere();
    g.add(im);
  }
  // Puntas rotas o deshilachadas: fibras sueltas.
  if (fray.length) {
    const fp = [], fc = [];
    for (let i = 0; i < fray.length; i += 7) { fp.push(...fray.slice(i, i + 6)); const c = fray[i + 6]; fc.push(c.r, c.g, c.b, c.r * 0.7, c.g * 0.7, c.b * 0.7); }
    const fg = new THREE.BufferGeometry(); fg.setAttribute("position", new THREE.Float32BufferAttribute(fp, 3)); fg.setAttribute("color", new THREE.Float32BufferAttribute(fc, 3));
    g.add(new THREE.LineSegments(fg, withSway(new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.85 }))));
  }
  // «?» = valor vacío (no es cero); «0» = cero registrado.
  for (const [kind, list] of Object.entries(marks)) {
    if (!list.length) continue;
    const { t, aspect } = labelTexture(kind === "q" ? "?" : "0", kind === "q" ? "#3a3f4a" : "#1d2b24", kind === "q" ? "#e8ebf0" : "#9fe0b8");
    const mat = withSway(new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthWrite: false }));
    const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(aspect * 0.7, 0.7), mat, list.length);
    list.forEach((p, i) => im.setMatrixAt(i, _m4.makeTranslation(p.x, p.y, p.z + 0.3)));
    im.computeBoundingSphere(); g.add(im);
  }
  // Cajas invisibles para elegir cada cuerda con el puntero.
  const pick = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ visible: false }), entries.length);
  entries.forEach((e, i) => {
    const mid = e.top.clone().lerp(e.end, 0.5), dv = e.end.clone().sub(e.top), l = dv.length();
    _q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dv.normalize());
    pick.setMatrixAt(i, _m4.compose(mid, _q, _s3.set(e.info.sub ? 0.45 : STEP * 0.95, l, 0.8)));
  });
  pick.computeBoundingSphere(); g.add(pick);

  let lo = 0, hi = rec.cords.length - 1;
  if (rec.m && rec.k !== "QU1001") { const rs = Object.values(rec.m.roles); lo = Math.min(...rs.map((r) => r[0])); hi = Math.max(...rs.map((r) => r[1])); }
  return { rec, group: g, entries, pick, xs, lo, hi, width, sag, stats, defLen };
}

// Bandas de los grupos del modelo, sobre el fondo detrás de las cuerdas.
function groupBands(Q, wallZ) {
  const out = new THREE.Group(), labs = [];
  if (!Q.rec.m) return { out, labs };
  const win = Q.entries.filter((e) => !e.info.sub && e.info.idx >= Q.lo && e.info.idx <= Q.hi);
  const depth = Math.max(10, ...win.map((e) => -e.end.y)) + 3;
  const gx = Q.group.position.x;
  ROLE_ORDER.forEach((role) => {
    const r = Q.rec.m.roles[role];
    if (!r) return;
    const x0 = gx + Q.xs[r[0]] - STEP * 0.5, x1 = gx + Q.xs[r[1]] + STEP * 0.5;
    const col = new THREE.Color(ROLE_COLORS[role]);
    const band = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, depth), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.075, depthWrite: false, toneMapped: false }));
    band.position.set((x0 + x1) / 2, Q.group.position.y - depth / 2 + 1.5, wallZ + 0.05);
    out.add(band);
    const top = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, 0.22), new THREE.MeshBasicMaterial({ color: col, toneMapped: false }));
    top.position.set((x0 + x1) / 2, Q.group.position.y + 2.2, wallZ + 0.08);
    out.add(top);
    const cat = DATA.groups[role] ? DATA.groups[role].categoria.split(" (")[0] : "";
    const el = document.createElement("div"); el.className = "lab grp";
    el.innerHTML = `<b style="background:${ROLE_COLORS[role]}">G${role}</b>`;
    el.title = cat;
    $("#labels").appendChild(el);
    labs.push({ el, pos: new THREE.Vector3((x0 + x1) / 2, Q.group.position.y + 2.6, wallZ + 0.1), scene: "quipu" });
  });
  return { out, labs };
}

function clearQuipu() {
  const S = quipu.scene;
  for (let i = S.children.length - 1; i >= 0; i--) {
    const o = S.children[i]; S.remove(o);
    o.traverse((n) => { if (n.geometry && !Object.values(KG).includes(n.geometry)) n.geometry.dispose(); if (n.material) [].concat(n.material).forEach((m) => m.dispose()); });
  }
  quipu.labels.forEach((l) => l.el.remove());
  quipu.labels = []; quipu.A = quipu.B = null; quipu.hover = quipu.sel = null;
}

function renderQuipu(rec) {
  clearQuipu();
  const S = quipu.scene;
  const A = buildQuipu(rec, 0);
  S.add(A.group);
  quipu.A = A;
  const compare = $("#tg-compare").checked && rec.k !== "QU1001";
  let B = null;
  if (compare) {
    const depthA = Math.max(20, A.stats.maxLen);
    B = buildQuipu(MODEL, -(depthA + 14));
    // Alinea el modelo con el comienzo de la ventana del registro.
    B.group.position.x = A.xs[A.lo] - B.xs[0];
    S.add(B.group);
    quipu.B = B;
  }
  const wallZ = -7;
  // Fondo de tela oscura, luces de sala.
  const wallW = Math.max(400, A.width * 2 + 200), wallH = 600;
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(wallW, wallH), new THREE.MeshStandardMaterial({ color: 0x14110e, roughness: 1, metalness: 0 }));
  wall.position.set(A.width / 2, -wallH / 2 + 40, wallZ); wall.receiveShadow = true; S.add(wall);
  S.add(new THREE.HemisphereLight(0xfff1e0, 0x0a0806, 0.35));
  const span = Math.max(A.width, 30), deep = Math.max(30, A.stats.maxLen + (B ? B.stats.maxLen + 20 : 0));
  const key = new THREE.DirectionalLight(0xffe6c8, 2.4);
  key.position.set(A.width * 0.3 - 30, 40, 70); key.target.position.set(A.width / 2, -deep / 2, 0);
  key.castShadow = true;
  const sc = key.shadow.camera, ext = Math.max(span, deep) * 0.75 + 20;
  sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 400;
  key.shadow.mapSize.set(span > 300 ? 4096 : 2048, span > 300 ? 4096 : 2048);
  key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 4;
  S.add(key, key.target);
  const rim = new THREE.DirectionalLight(0x9fb8ff, 0.9); rim.position.set(A.width + 40, 30, -30); S.add(rim);
  const pool = new THREE.SpotLight(0xffc98a, 900, 0, Math.PI / 5, 1, 1.6);
  pool.position.set(A.width / 2, 60, 40); pool.target.position.set(A.width / 2, -deep / 2, wallZ); S.add(pool, pool.target);
  S.fog = new THREE.Fog(0x07070a, 160 + span * 0.6, 420 + span * 1.2);

  if ($("#tg-groups").checked) {
    for (const Q of [A, B]) {
      if (!Q) continue;
      const { out, labs } = groupBands(Q, wallZ);
      S.add(out); quipu.labels.push(...labs);
    }
  }
  // Resaltes de cuerda (puntero y selección): una franja de luz sobre el fondo.
  const mk = (c, o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, toneMapped: false })); m.visible = false; S.add(m); return m; };
  quipu.hoverMark = mk(0xffffff, 0.12); quipu.selMark = mk(0xffd400, 0.22);

  quipu.depth = deep;
  quipu.growTo = deep + 30;
  quipu.grow = RM.matches || !motion() ? quipu.growTo : 1.5;
  quipu.clip.constant = quipu.grow;
  bloomPass.strength = 0.18; bloomPass.threshold = 0.85;
  return { A, B };
}
function quipuFrame(A, B) {
  // Encuadra la ventana que coincide con el modelo (o todo el registro).
  const x0 = A.xs[A.lo] - 2, x1 = A.xs[A.hi] + 2;
  const top = 4, bottom = -(B ? -B.group.position.y + B.stats.maxLen : Math.max(A.stats.maxLen, 12)) - 3;
  const cx = (x0 + x1) / 2, cy = (top + bottom) / 2, w = x1 - x0, h = top - bottom;
  // Zona útil de la pantalla: debajo del título y arriba de la barra; a la izquierda de la ficha en escritorio.
  const asp = camera.aspect, vf = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
  const wide = innerWidth > 1100, fw = wide ? 0.68 : 0.92, fh = 0.66;
  let dist = Math.max(h / (vf * fh), w / (vf * asp * fw)) + 4;
  const maxD = 340; let tx = cx;
  if (dist > maxD) { dist = maxD; tx = x0 + (maxD * vf * asp * fw) / 2; }
  const sx = wide ? 0.15 * dist * vf * asp : 0, sy = 0.06 * dist * vf;
  return { pos: new THREE.Vector3(tx + sx, cy + sy + h * 0.04, dist), target: new THREE.Vector3(tx + sx, cy + sy, 0) };
}

// ---------------------------------------------------------------- vistas
function setView(v) {
  view = v;
  document.body.dataset.vista = v;
  renderPass.scene = v === "cosmos" ? cosmos.scene : quipu.scene;
  $("#back").hidden = v === "cosmos";
  $("#ficha").hidden = v === "cosmos";
  $("#ficha").classList.remove("open"); $("#ficha-tg").setAttribute("aria-expanded", "false");
  $("#tip").hidden = true;
  if (v === "cosmos") {
    bloomPass.strength = 0.95; bloomPass.threshold = 0.12;
    controls.minDistance = 6; controls.maxDistance = 520; controls.enablePan = true;
    controls.minPolarAngle = 0.05; controls.maxPolarAngle = Math.PI * 0.62; controls.minAzimuthAngle = -Infinity; controls.maxAzimuthAngle = Infinity;
    controls.autoRotate = motion(); controls.autoRotateSpeed = 0.35;
    camera.near = 0.5; camera.far = 6000;
  } else {
    controls.autoRotate = false;
    controls.minDistance = 2; controls.maxDistance = 900; controls.enablePan = true; controls.screenSpacePanning = true;
    controls.minPolarAngle = Math.PI * 0.18; controls.maxPolarAngle = Math.PI * 0.78; controls.minAzimuthAngle = -Math.PI * 0.42; controls.maxAzimuthAngle = Math.PI * 0.42;
    camera.near = 0.1; camera.far = 3000;
  }
  camera.updateProjectionMatrix();
  setHeader();
  setLegend();
  req();
}
function setHeader() {
  if (view === "cosmos") {
    const nv = DATA.records.filter(isValid).length, ne = DATA.records.filter((r) => r.m && r.k !== "QU1001").length;
    $("#eyebrow").textContent = `Corpus Open Quipu · ${DATA.records.length - 1} registros`;
    $("#title").textContent = "Constelación de Huánuco";
    $("#subtitle").textContent = `En el centro, el quipu de Huánuco de 1549. Cuanto más cerca, más se parece a su firma. ${ne} registros se pudieron evaluar; los hilos llegan a los ${nv} que superan a sus propias mezclas.`;
    return;
  }
  const r = current;
  $("#eyebrow").textContent = r.k === "QU1001" ? "La ficha modelo · reconstrucción moderna" : FINAL[r.kh] ? "Candidato condicional" : r.rank ? `Puesto ${r.rank} por puntaje` : "Registro del corpus";
  $("#title").textContent = r.k === "QU1001" ? "QU1001 · Huánuco 1549" : `${nameOf(r)}${r.prov ? " · " + r.prov : ""}`;
  $("#subtitle").textContent = r.k === "QU1001" ? "26 colgantes y 2 subsidiarias en 7 grupos: (800 + 700) + 500 servicios estatales y (800 + 580) + 500 locales."
    : `${r.cords.length} cuerdas de nivel 1 · reconstrucción desde los datos del registro, no un escaneo`;
}
function setLegend() {
  const L = $("#legend");
  if (view === "cosmos") {
    L.innerHTML = `<span><i style="background:#ff5d86;box-shadow:0 0 8px #ff5d86"></i>Huánuco 1549</span>
      <span><i style="background:var(--gold);box-shadow:0 0 8px var(--gold)"></i>Candidato condicional</span>
      <span><i style="background:#fff;box-shadow:0 0 6px #fff"></i>Supera a sus mezclas (p &lt; 0,05)</span>
      <span><i style="background:#8a93a3"></i>Evaluado</span><span><i style="background:#3b404b"></i>No evaluado</span>
      <span>Color = color dominante de sus cuerdas · altura = tamaño</span>`;
    return;
  }
  const g = $("#tg-groups").checked && current.m;
  L.innerHTML = (g ? ROLE_ORDER.map((r) => `<span><i class="band" style="background:${ROLE_COLORS[r]}"></i>G${r} · ${esc((DATA.groups[r] || {}).categoria?.split(" (")[0] || "")}</span>`).join("") : "")
    + `<span><b>?</b> vacío (no es cero)</span><span>Arrastra para girar · rueda para acercar · <kbd>←</kbd> <kbd>→</kbd> cuerdas · <kbd>Esc</kbd> volver</span>`;
}

let busy = false;
function openRecord(rec, opts = {}) {
  if (busy) return;
  busy = true;
  current = rec;
  try { history.replaceState(null, "", "#" + nameOf(rec)); } catch (e) {}
  markList();
  const go = () => {
    $("#fade").classList.add("on");
    setTimeout(() => {
      const { A, B } = renderQuipu(rec);
      setView("quipu");
      renderFicha(rec);
      const f = quipuFrame(A, B);
      quipu.frame = f;
      // Llegada: desde arriba y lejos, bajando hacia el quipu mientras las cuerdas se despliegan.
      const start = f.pos.clone().add(new THREE.Vector3(-f.pos.z * 0.35, f.pos.z * 0.55, f.pos.z * 0.9));
      flyCamera(start, f.target.clone().add(new THREE.Vector3(0, 6, 0)), 0);
      $("#fade").classList.remove("on");
      flyCamera(f.pos, f.target, opts.fast ? 700 : 1700, () => { busy = false; });
      if (RM.matches) busy = false;
      announce(`${nameOf(rec)}. ${A.entries.length} cuerdas. Usa las flechas para recorrerlas.`);
      if (!opts.keepFocus) renderer.domElement.focus({ preventScroll: true });
    }, RM.matches ? 0 : 280);
  };
  if (view === "cosmos" && !opts.direct) {
    const d = cosmos.data.find((x) => x.rec === rec);
    cosmos.points.material.uniforms.uSel.value = cosmos.data.indexOf(d);
    controls.autoRotate = false;
    const dir = camera.position.clone().sub(d.pos).normalize();
    flyCamera(d.pos.clone().add(dir.multiplyScalar(d.kind === 4 ? 9 : 5)), d.pos, 1000, go);
  } else go();
}
function backToCosmos(opts = {}) {
  if (view === "cosmos") return;
  const from = current && cosmos.data.find((x) => x.rec === current);
  $("#fade").classList.add("on");
  setTimeout(() => {
    setView("cosmos");
    clearQuipu();
    if (from) { flyCamera(from.pos.clone().add(new THREE.Vector3(0, 3, 7)), from.pos, 0); }
    $("#fade").classList.remove("on");
    flyCamera(opts.pos || COSMOS_HOME.pos, opts.target || COSMOS_HOME.target, 1600, () => { controls.autoRotate = motion() && !opts.pos; });
    cosmos.points.material.uniforms.uSel.value = -1;
    try { history.replaceState(null, "", location.pathname); } catch (e) {}
    current = null; markList();
    announce("Constelación del corpus.");
  }, RM.matches ? 0 : 280);
}

// ---------------------------------------------------------------- puntero y teclado
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
ray.params.Points.threshold = 1.1;
function castAt(e) {
  const r = renderer.domElement.getBoundingClientRect();
  ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
}
function cosmosHit(e) {
  castAt(e);
  const hits = ray.intersectObject(cosmos.points).filter((h) => cosmos.points.geometry.attributes.vis.array[h.index] > 0.5);
  if (!hits.length) return null;
  hits.sort((a, b) => a.distanceToRay - b.distanceToRay);
  return hits[0].index;
}
function quipuHit(e) {
  castAt(e);
  let best = null;
  for (const Q of [quipu.A, quipu.B]) {
    if (!Q) continue;
    const h = ray.intersectObject(Q.pick, false)[0];
    if (h && (!best || h.distance < best.h.distance)) best = { h, Q };
  }
  return best ? { Q: best.Q, e: best.Q.entries[best.h.instanceId] } : null;
}
function onPointer(e) {
  const tip = $("#tip");
  if (view === "cosmos") {
    const i = cosmosHit(e);
    cosmos.points.material.uniforms.uHover.value = i ?? -1;
    renderer.domElement.style.cursor = i != null ? "pointer" : "";
    if (i == null) { tip.hidden = true; req(); return; }
    const r = cosmos.data[i].rec;
    tip.innerHTML = `<b>${esc(r.k === "QU1001" ? "QU1001 · Huánuco 1549" : nameOf(r))}</b>${FINAL[r.kh] ? ` · <span style="color:var(--gold)">${esc(FINAL[r.kh])}</span>` : ""}<br>${esc(r.prov || (r.k === "QU1001" ? "reconstrucción de la visita de 1549" : "sin procedencia"))} · ${r.cords.length} cuerdas<br><span class="m">${r.m ? `puntaje ${fmt(r.m.score)} · p ${r.m.p == null ? "—" : fmt(r.m.p)}` : esc(r.st)}</span>`;
  } else {
    const hit = quipuHit(e);
    setHover(hit);
    renderer.domElement.style.cursor = hit ? "pointer" : "";
    if (!hit) { tip.hidden = true; return; }
    tip.innerHTML = cordTip(hit.Q, hit.e);
  }
  tip.style.left = e.clientX + "px"; tip.style.top = e.clientY + "px";
  const tw = 330; if (e.clientX + tw > innerWidth) tip.style.left = (e.clientX - tw) + "px";
  tip.hidden = false; req();
}
function markCord(mark, Q, e) {
  if (!mark) return;
  if (!e) { mark.visible = false; req(); return; }
  const dv = e.end.clone().sub(e.top), l = dv.length() + 1.4;
  mark.scale.set(e.info.sub ? 0.7 : STEP * 1.1, l, 1);
  mark.position.set((e.top.x + e.end.x) / 2 + Q.group.position.x, (e.top.y + e.end.y) / 2 + Q.group.position.y, -6.9);
  mark.rotation.z = Math.atan2(dv.x, -dv.y);
  mark.visible = true; req();
}
function setHover(hit) { quipu.hover = hit; markCord(quipu.hoverMark, hit && hit.Q, hit && hit.e); }
function onClick(e) {
  if (view === "cosmos") { const i = cosmosHit(e); if (i != null) openRecord(cosmos.data[i].rec); return; }
  const hit = quipuHit(e);
  if (hit) selectCord(hit.Q, hit.e, true);
}
function cordWhere(e) {
  return e.info.sub ? `subsidiaria de la cuerda ${esc(e.info.parent)}` : `${e.info.top ? "cuerda superior" : "cuerda"} ${esc(e.cord.o ?? e.info.idx + 1)}`;
}
function knotList(c) {
  const kn = c.kn || [];
  if (!kn.length) return "";
  const groups = [];
  kn.forEach(([t, d, vt, n, p]) => {
    const lab = LONG.includes(t) ? `L${n || vt || ""}` : t === "E" || t === "EE" ? "E" : "S";
    const last = groups[groups.length - 1];
    if (last && last.lab === lab && last.p === p && last.d === d) last.n++; else groups.push({ lab, p, d, n: 1 });
  });
  return groups.map((g) => `<span>${g.n > 1 ? g.n + "×" : ""}${g.lab}${g.d && g.d !== "U" ? " " + g.d : ""}${g.p != null ? " · " + fmt(g.p, g.p % 1 ? 1 : 0) + " cm" : ""}</span>`).join("");
}
function cordTip(Q, e) {
  const c = e.cord;
  return `<b>${esc(nameOf(Q.rec))}</b> · ${cordWhere(e)}<br>valor <b>${c.v == null ? "vacío (no es cero)" : c.v}</b> · ${esc(colorText(c))}<br>
    <span class="m">${c.ln ? "largo " + cm(c.ln) : "largo sin registro (se dibuja de " + cm(Math.round(e.len)) + ")"}${c.tw ? " · torsión " + c.tw : ""}${c.fb ? " · " + esc(FIBER[c.fb] || c.fb) : ""}${c.te ? " · punta " + esc(TERM[c.te] || c.te) : ""}</span>`;
}
function selectCord(Q, e, fly) {
  quipu.sel = { Q, e };
  markCord(quipu.selMark, Q, e);
  const c = e.cord;
  const box = $("#cordcard");
  if (box) {
    box.hidden = false;
    box.innerHTML = `<header><b>${cordWhere(e)}</b><button class="x" type="button" aria-label="Cerrar cuerda" id="cord-x">✕</button></header>
      <dl class="facts">
        <dt>Valor</dt><dd>${c.v == null ? "vacío (no es cero)" : c.v}</dd>
        <dt>Color</dt><dd>${(c.c || []).map((k) => `<span class="sw" style="background:${cssOf(k)}"></span>`).join("")}${esc(colorText(c))}</dd>
        <dt>Largo</dt><dd>${c.ln ? cm(c.ln) : "sin registro · se dibuja de " + cm(Math.round(e.len))}</dd>
        <dt>Torsión</dt><dd>${c.tw || "sin registro"}</dd>
        <dt>Fibra</dt><dd>${esc(FIBER[c.fb] || c.fb || "sin registro")}</dd>
        <dt>Punta</dt><dd>${esc(TERM[c.te] || c.te || "sin registro")}</dd>
        ${c.at ? `<dt>Amarre</dt><dd>${c.at === "V" ? "verso (por detrás)" : c.at === "R" ? "recto (por delante)" : esc(c.at)}</dd>` : ""}
        ${(c.s || []).length ? `<dt>Subsidiarias</dt><dd>${c.s.length}</dd>` : ""}
      </dl>
      ${e.knots === "registrados" ? `<div><p class="note">Nudos registrados (tipo, dirección y posición desde el amarre):</p><div class="knots">${knotList(c)}</div></div>`
        : e.knots ? `<p class="note">Sin nudos registrados: se dibujan desde el valor, por posición decimal.</p>` : ""}`;
    if (innerWidth <= 760) { $("#ficha").classList.add("open"); $("#ficha-tg").setAttribute("aria-expanded", "true"); }
    box.scrollIntoView({ block: "nearest", behavior: RM.matches ? "auto" : "smooth" });
    $("#cord-x").onclick = () => { box.hidden = true; quipu.sel = null; markCord(quipu.selMark, null, null); };
  }
  announce(`${nameOf(Q.rec)}, ${cordWhere(e).replace(/<[^>]+>/g, "")}: valor ${c.v == null ? "vacío" : c.v}, color ${colorText(c)}${c.ln ? ", " + c.ln + " centímetros" : ""}.`);
  if (fly) {
    const mid = e.top.clone().lerp(e.end, 0.5).add(Q.group.position);
    const d = Math.max(16, e.len * 1.15), vf = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
    const sx = innerWidth > 1100 ? 0.15 * d * vf * camera.aspect : 0;
    const t = mid.clone().add(new THREE.Vector3(sx, 0, 0));
    flyCamera(new THREE.Vector3(t.x + d * 0.12, t.y + d * 0.08, d), t, 900);
  }
}
function cssOf(code) { const c = DATA.colors[code]; return c ? `rgb(${c.map((v) => Math.round(v * 255)).join(",")})` : "#888"; }
function onKey(e) {
  if (e.key === "Escape") { if (!$("#tour").hidden) { showTour(-1); return; } backToCosmos(); e.preventDefault(); return; }
  if (view !== "quipu" || !quipu.A) return;
  const list = quipu.A.entries.filter((x) => !x.info.sub);
  let i = quipu.sel && quipu.sel.Q === quipu.A && !quipu.sel.e.info.sub ? list.indexOf(quipu.sel.e) : quipu.A.lo - 1;
  if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
    const step = (e.shiftKey ? 10 : 1) * (e.key === "ArrowRight" ? 1 : -1);
    i = Math.max(0, Math.min(list.length - 1, i + step));
    selectCord(quipu.A, list[i], false);
    const x = list[i].top.x, f = controls.target.clone(), off = camera.position.clone().sub(f);
    if (Math.abs(x - f.x) > 6) { const t = new THREE.Vector3(x, f.y, f.z); flyCamera(t.clone().add(off), t, 400); }
    e.preventDefault();
  } else if (e.key === "Enter" && quipu.sel) { selectCord(quipu.sel.Q, quipu.sel.e, true); e.preventDefault(); }
  else if (e.key === "+" || e.key === "=" || e.key === "-") {
    const off = camera.position.clone().sub(controls.target).multiplyScalar(e.key === "-" ? 1.25 : 0.8);
    flyCamera(controls.target.clone().add(off), controls.target.clone(), 250); e.preventDefault();
  }
}
function announce(t) { $("#live").textContent = t; }

// Etiquetas HTML proyectadas sobre la escena.
const _v = new THREE.Vector3();
function placeLabels() {
  const W = innerWidth, H = innerHeight;
  for (const l of cosmos.labels) {
    if (view !== "cosmos") { l.el.hidden = true; continue; }
    _v.copy(l.pos).project(camera);
    const dist = camera.position.distanceTo(l.pos);
    const show = _v.z < 1 && Math.abs(_v.x) < 1.05 && Math.abs(_v.y) < 1.05 && dist < 260;
    l.el.hidden = !show;
    if (show) { l.el.style.transform = `translate(${(_v.x * 0.5 + 0.5) * W}px, ${(-_v.y * 0.5 + 0.5) * H}px) translate(-50%, -100%)`; l.el.style.opacity = String(Math.max(0.35, Math.min(1, 1.6 - dist / 160))); }
  }
  for (const l of quipu.labels) {
    if (view !== "quipu") { l.el.hidden = true; continue; }
    _v.copy(l.pos).project(camera);
    const show = _v.z < 1 && Math.abs(_v.x) < 1.1 && Math.abs(_v.y) < 1.1;
    l.el.hidden = !show;
    if (show) l.el.style.transform = `translate(${(_v.x * 0.5 + 0.5) * W}px, ${(-_v.y * 0.5 + 0.5) * H}px) translate(-50%, -100%)`;
  }
}

// ---------------------------------------------------------------- lista y ficha
function renderList() {
  const q = $("#q").value.trim().toLowerCase();
  const items = DATA.records.filter((r) => {
    if (r.k !== "QU1001") {
      if (filter === "validados" && !isValid(r)) return false;
      if (filter === "evaluados" && !r.m) return false;
    }
    return !q || [r.k, r.kh, r.qu, r.prov, r.alias].some((v) => v && String(v).toLowerCase().includes(q));
  });
  const colOf = (r) => { const d = cosmos.data.find((x) => x.rec === r); return d ? "#" + d.color.getHexString() : "#888"; };
  $("#records").innerHTML = items.slice(0, 300).map((r) => `<li><button type="button" data-k="${esc(r.k)}" aria-current="${current === r}">
      <span class="dot" style="color:${colOf(r)};background:${colOf(r)}"></span>
      <span class="nm">${esc(r.k === "QU1001" ? "QU1001 · Huánuco" : nameOf(r))}</span><span class="sc">${r.m ? fmt(r.m.score) : ""}</span>
      <span class="sub">${FINAL[r.kh] ? `<span class="fin">${esc(FINAL[r.kh])}</span> · ` : ""}${esc(r.prov || (r.k === "QU1001" ? "la ficha modelo" : "sin procedencia"))} · ${r.cords.length} cuerdas${r.m && r.m.p != null ? " · p " + fmt(r.m.p) : ""}</span>
    </button></li>`).join("") + (items.length > 300 ? `<li class="empty">${items.length - 300} más: escribe para buscar.</li>` : "") + (!items.length ? `<li class="empty">Sin resultados.</li>` : "");
}
function markList() { document.querySelectorAll("#records button").forEach((b) => b.setAttribute("aria-current", current && b.dataset.k === current.k)); }
function matrixFor(rec) { const c = DATA.matriz && DATA.matriz.candidatos; return c ? c.find((x) => x.kh === rec.kh) : null; }
function propChart(rec) {
  const cats = rec.m.cats, W = 340, H = 140, pad = 26, bw = (W - pad - 8) / cats.length;
  const max = Math.max(...cats.map((c) => Math.max(c.proporcion, c.proporcion_modelo)), 0.25);
  const y = (v) => H - 20 - (v / max) * (H - 34);
  let s = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Proporción de cada grupo: registro frente al modelo">`;
  [0, 0.1, 0.2, 0.3].filter((t) => t <= max).forEach((t) => { s += `<line x1="${pad}" x2="${W - 4}" y1="${y(t)}" y2="${y(t)}" stroke="#262b38"/><text x="0" y="${y(t) + 3}" fill="#6f7888" font-size="10" font-family="IBM Plex Mono">${Math.round(t * 100)}%</text>`; });
  cats.forEach((c, i) => {
    const x = pad + i * bw + 4;
    s += `<rect x="${x}" y="${y(c.proporcion_modelo)}" width="${bw / 2 - 4}" height="${H - 20 - y(c.proporcion_modelo)}" fill="#3a4152" rx="2"/>`;
    s += `<rect x="${x + bw / 2 - 3}" y="${y(c.proporcion)}" width="${bw / 2 - 4}" height="${H - 20 - y(c.proporcion)}" fill="${ROLE_COLORS[c.grupo_modelo]}" rx="2"/>`;
    s += `<text x="${x + bw / 2 - 8}" y="${H - 5}" fill="#8a93a3" font-size="10" font-family="IBM Plex Mono">G${c.grupo_modelo}</text>`;
  });
  return s + `</svg><p class="note">Gris: Huánuco (800 : 700 : 800 : 580 : 500 : 500). Color: este registro.</p>`;
}
function physical(rec, st) {
  const fib = Object.entries(st.fiber).sort((a, b) => b[1] - a[1]).map(([k, n]) => `${esc(FIBER[k] || k)} (${n})`).join(", ");
  const term = Object.entries(st.term).sort((a, b) => b[1] - a[1]).map(([k, n]) => `${esc(TERM[k] || k)} (${n})`).join(", ");
  const pc = rec.pc || {}, n = quipu.A.entries.length;
  return `<dl class="facts">
    <dt>Cuerdas</dt><dd>${n} (con subsidiarias)</dd>
    <dt>Largo</dt><dd>${st.lenKnown} de ${n} con largo registrado${st.lenKnown < n ? ` · las demás se dibujan de ${cm(Math.round(quipu.A.defLen))}` : ""}</dd>
    <dt>Nudos</dt><dd>${st.knotsReg} cuerdas con nudos registrados${st.knotsVal ? ` · ${st.knotsVal} dibujadas desde el valor` : ""}</dd>
    <dt>Fibra</dt><dd>${fib || "sin registro"}</dd>
    <dt>Puntas</dt><dd>${term || "sin registro"}</dd>
    <dt>Vacíos</dt><dd>${st.missing} cuerdas sin valor (translúcidas, con «?»)</dd>
    <dt>Principal</dt><dd>${pc.ln ? cm(pc.ln) : "largo sin registro"}${pc.fb ? " · " + esc(FIBER[pc.fb] || pc.fb) : ""}${pc.tw ? " · torsión " + pc.tw : ""}${pc.be ? " · comienzo " + esc(BEGIN[pc.be] || pc.be) : ""}${pc.te ? " · final " + esc(TERM[pc.te] || pc.te) : ""}</dd>
  </dl>
  <p class="note">Datos: Open Quipu, edición Large (OKR 2.1.0, MIT). Son datos el largo, la posición y el tipo de cada nudo, la torsión, la fibra, la punta, el amarre y el color (código Ascher). Son convenciones del visor el grosor, la curvatura, la separación entre cuerdas de un mismo grupo, el vaivén y la luz.</p>`;
}
function renderFicha(rec) {
  const F = $("#ficha"), st = quipu.A.stats;
  const pre = (rec.alias || "").match(/^[A-Z]+/);
  const who = pre ? ({ AS: "Marcia y Robert Ascher", UR: "Gary Urton y base de Harvard" }[pre[0]] || pre[0]) : "sin dato";
  let h = "";
  if (rec.k === "QU1001") {
    h += `<p class="verdict">La reconstrucción moderna (Alejo Rojas) del quipu leído en la visita de 1549 a los chupaychu de Huánuco. No es un quipu arqueológico: es la firma que buscamos en el corpus.</p>`;
  } else if (FINAL[rec.kh]) {
    h += `<p class="verdict">${esc(FINAL[rec.kh][0].toUpperCase() + FINAL[rec.kh].slice(1))}: resiste la mayoría de los ataques, pero no todos.</p>`;
  } else if (!rec.m) {
    const reason = { "menos de 6 grupos": "tiene menos de 6 grupos registrados, y la firma necesita 6.", "grupos con valores vacíos": "todas sus ventanas tienen algún grupo con un valor vacío; un vacío no es cero, así que no se suma.", "mezclas insuficientes": "hay menos de 20 mezclas evaluables: no se puede probar contra el azar." };
    h += `<p class="verdict no">No evaluado: ${esc(reason[rec.st] || rec.st)}</p>`;
  } else {
    h += `<p class="verdict ${isValid(rec) ? "" : "no"}">${isValid(rec) ? "Supera a sus propias mezclas (p < 0,05), pero no está entre los candidatos condicionales." : "Sus propias mezclas lo alcanzan: el parecido puede ser casualidad."}</p>`;
  }
  h += `<div class="cordcard" id="cordcard" hidden></div>`;
  if (rec.m) {
    const m = rec.m;
    h += `<div class="kv">
      <div><small>Puntaje</small><b>${fmt(m.score)}</b><div class="bar"><i style="width:${m.score * 100}%"></i></div></div>
      <div><small>p contra mezcla</small><b>${m.p == null ? "—" : fmt(m.p)}</b><small>${rec.k === "QU1001" ? "modelo" : m.p == null ? "sin prueba" : m.p < 0.05 ? "supera" : "lo alcanzan"}</small></div>
      <div><small>Bloques</small><b>${m.est}/${m.loc}</b><small>Huánuco 2000/1880</small></div></div>`;
    const mx = matrixFor(rec);
    if (mx) h += `<div class="attk">Ataques superados: <b>${mx.ataques_superados} de ${mx.ataques_total}</b><br>Punto débil: ${esc(mx.punto_debil)} · <a href="validacion.html#matriz">ver la matriz</a></div>`;
    const ok = m.cats.filter((c) => c.coincide).length;
    h += `<div><h2>Grupos del modelo · ${ok} de 6 coinciden</h2><table class="cats">` + m.cats.map((c) => `<tr>
      <td class="mk ${c.coincide ? "y" : "n"}">${c.coincide ? "✔" : "✘"}<span class="sr">${c.coincide ? "coincide" : "no coincide"}</span></td>
      <td><span class="sw" style="background:${ROLE_COLORS[c.grupo_modelo]}"></span>G${c.grupo_modelo} · ${esc(c.categoria.split(" (")[0])}<br><span class="note">${esc(c.bloque)} · color ${esc(c.color_dominante)}</span></td>
      <td class="n">${c.suma}<br><span class="note">${fmt(c.proporcion * 100, 1)} % · mod. ${fmt(c.proporcion_modelo * 100, 1)} %</span></td></tr>`).join("") +
      `</table><p class="note">Coincide si la proporción del grupo queda a ±5 puntos de la del modelo.</p></div>`;
    h += `<div><h2>Proporciones</h2>${propChart(rec)}</div>`;
  }
  h += `<div><h2>Cuerpo físico</h2>${physical(rec, st)}</div>`;
  if (rec.k !== "QU1001") h += `<div><h2>Procedencia</h2><dl class="facts">
    <dt>Lugar</dt><dd>${esc(rec.prov || "sin dato en el corpus")}</dd><dt>Custodia</dt><dd>${esc(rec.mus || "sin dato")}</dd>
    <dt>Registro</dt><dd>${esc(rec.qu)}${rec.alias ? " · " + esc(rec.alias) : ""} · ${esc(who)}</dd>
    <dt>Comunidad</dt><dd>Sin dato. Las etiquetas de Local Contexts las asigna la comunidad; este espacio queda reservado.</dd></dl></div>`;
  h += `<p class="note">Haz clic en una cuerda para ver sus datos. ¿Puede ser casualidad? Mezclas, modelos falsos y la matriz de ataques están en <a href="validacion.html">¿Es casualidad?</a> · <a href="explorador-clasico.html#${esc(nameOf(rec))}">vista clásica de este registro</a></p>`;
  F.innerHTML = h;
  F.scrollTop = 0;
}

// ---------------------------------------------------------------- recorrido guiado
const TOUR = [
  { v: "cosmos", cam: [0, 62, 118], t: "Una constelación de quipus", p: "Cada luz es un registro del corpus Open Quipu. En el centro brilla Huánuco 1549. La distancia al centro es el puntaje de la firma: cuanto más cerca, más se parece. Los registros sin una ventana completa quedan en el borde, sin evaluar." },
  { v: "cosmos", cam: [16, 22, 40], t: "Los hilos", p: "Los hilos unen a Huánuco con los registros que superan a sus propias mezclas: el parecido no se explica moviendo sus cuerdas al azar. En dorado, los cuatro candidatos condicionales." },
  { v: "quipu", k: "QU1001", t: "El modelo", p: "QU1001: la reconstrucción del quipu de Huánuco de 1549. Las bandas de color son sus grupos: servicios estatales (800 + 700) + 500 = 2.000 y locales (800 + 580) + 500 = 1.880." },
  { v: "quipu", k: "KH0494", t: "KH0494 · Incahuasi", p: "El candidato más robusto: supera 2.000 mezclas y es específico de Huánuco. Lo que ves es su cuerpo registrado: cada cuerda con su largo, cada nudo en su centímetro, la torsión de cada hilo. Haz clic en una cuerda para leerla." },
  { v: "quipu", k: "KH0008", compare: true, t: "KH0008 · con Huánuco debajo", p: "También supera a sus mezclas, pero lo que lo distingue es el color de los grupos, no las sumas. Con colores gruesos deja de superar a sus mezclas." },
  { v: "quipu", k: "KH0480", t: "KH0480 · Pachacamac", p: "Resiste el color grueso y la mezcla por grupos; su especificidad queda en el límite. Es parte de un objeto compuesto del museo de Berlín." },
  { v: "cosmos", cam: [-70, 40, 80], t: "¿Es casualidad?", p: "Hay más coincidencias que en las mezclas al azar. Pero 20 modelos falsos con las mismas sumas en otro orden dan un exceso parecido: la regularidad es de los quipus en general, no solo de Huánuco.", link: ["validacion.html", "Ver mezclas y modelos falsos"] },
  { v: "cosmos", cam: [0, 120, 30], t: "Lo que no afirmamos", p: "Ninguno resiste los ocho ataques. Una coincidencia es una estructura compatible, no una traducción, y lo poco que parece propio de Huánuco depende de colores que no están en el testimonio de 1549.", link: ["validacion.html#matriz", "Ver la matriz de ataques"] },
];
let tourAt = -1;
function showTour(i) {
  const box = $("#tour");
  tourAt = i;
  if (i < 0 || i >= TOUR.length) { box.hidden = true; return; }
  const st = TOUR[i];
  if (st.v === "cosmos") {
    const pos = new THREE.Vector3(...st.cam);
    if (view === "quipu") backToCosmos({ pos, target: COSMOS_HOME.target });
    else { controls.autoRotate = false; flyCamera(pos, COSMOS_HOME.target, 1800); }
  } else {
    const rec = byKey(st.k);
    $("#tg-compare").checked = !!st.compare;
    if (rec) { busy = false; openRecord(rec, { keepFocus: true, direct: view === "quipu" }); }
  }
  box.innerHTML = `<div class="prog"><i style="width:${((i + 1) / TOUR.length) * 100}%"></i></div><h2 id="tour-h">${esc(st.t)}</h2><p>${esc(st.p)}${st.link ? ` <a href="${st.link[0]}">${esc(st.link[1])} →</a>` : ""}</p>
    <div class="row"><span class="n">${i + 1} / ${TOUR.length}</span>
    <button type="button" class="chip" id="tour-prev" ${i === 0 ? "disabled" : ""}>Anterior</button>
    <button type="button" class="chip primary" id="tour-next">${i === TOUR.length - 1 ? "Terminar" : "Siguiente"}</button>
    <button type="button" class="chip ghost" id="tour-x" aria-label="Cerrar recorrido">✕</button></div>`;
  box.hidden = false;
  $("#tour-prev").onclick = () => showTour(i - 1);
  $("#tour-next").onclick = () => showTour(i + 1);
  $("#tour-x").onclick = () => { showTour(-1); $("#tour-btn").focus(); };
  $("#tour-next").focus({ preventScroll: true });
}

// ---------------------------------------------------------------- arranque
async function loadData() {
  const res = await fetch("datos/quipus_visor.json");
  if (!res.ok) throw new Error("HTTP " + res.status);
  const total = Number(res.headers.get("content-length")) || 0;
  if (!res.body || !total) return res.json();
  const reader = res.body.getReader(), chunks = []; let got = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value); got += value.length;
    $("#loader-bar").style.width = Math.min(100, (got / total) * 100) + "%";
  }
  const buf = new Uint8Array(got); let o = 0; for (const c of chunks) { buf.set(c, o); o += c.length; }
  return JSON.parse(new TextDecoder().decode(buf));
}
async function start() {
  DATA = await loadData();
  MODEL = DATA.records.find((r) => r.k === "QU1001");
  $("#loader-msg").textContent = "Encendiendo la constelación…";
  await new Promise((r) => setTimeout(r, 30));
  initEngine();
  buildCosmos();
  applyFilter();
  renderList();
  setView("cosmos");
  const h = decodeURIComponent((location.hash || "").slice(1));
  const fromHash = h && byKey(h);
  if (fromHash) { openRecord(fromHash, { direct: true }); }
  else {
    camera.position.set(0, 260, 420); controls.target.copy(COSMOS_HOME.target); controls.update();
    flyCamera(COSMOS_HOME.pos, COSMOS_HOME.target, 2600, () => { controls.autoRotate = motion(); });
  }
  $("#loader").classList.add("done");

  $("#records").addEventListener("click", (e) => { const b = e.target.closest("button[data-k]"); if (b) { const r = DATA.records.find((x) => x.k === b.dataset.k); if (r) { $("#finder").classList.remove("open"); openRecord(r, { direct: view === "quipu" }); } } });
  $("#q").addEventListener("input", renderList);
  document.querySelectorAll(".chips .chip").forEach((b) => b.addEventListener("click", () => {
    filter = b.dataset.f;
    document.querySelectorAll(".chips .chip").forEach((x) => x.setAttribute("aria-pressed", x === b));
    applyFilter(); renderList();
  }));
  $("#back").addEventListener("click", () => backToCosmos());
  $("#tour-btn").addEventListener("click", () => showTour(0));
  $("#ficha-tg").addEventListener("click", () => { const o = $("#ficha").classList.toggle("open"); $("#ficha-tg").setAttribute("aria-expanded", o); });
  $("#finder-tg").addEventListener("click", () => { const o = $("#finder").classList.toggle("open"); $("#finder-tg").setAttribute("aria-expanded", o); });
  const rerender = () => {
    if (view !== "quipu" || !current) return;
    const keep = { p: camera.position.clone(), t: controls.target.clone() }, hadB = !!quipu.B;
    renderQuipu(current); renderFicha(current); setLegend();
    quipu.grow = quipu.growTo; quipu.clip.constant = quipu.grow;
    if (!!quipu.B !== hadB) { const f = quipuFrame(quipu.A, quipu.B); flyCamera(f.pos, f.target, 900); } else flyCamera(keep.p, keep.t, 0);
  };
  $("#tg-groups").addEventListener("change", rerender);
  $("#tg-compare").addEventListener("change", rerender);
  $("#tg-motion").addEventListener("change", () => { U.uSway.value = motion() ? 1 : 0; controls.autoRotate = view === "cosmos" && motion(); req(); });
  RM.addEventListener?.("change", () => { controls.enableDamping = !RM.matches; U.uSway.value = motion() ? 1 : 0; });
  U.uSway.value = motion() ? 1 : 0;
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && document.activeElement !== renderer.domElement) { if (!$("#tour").hidden) showTour(-1); else backToCosmos(); } });
  window.addEventListener("hashchange", () => {
    const k = decodeURIComponent(location.hash.slice(1)), r = k && byKey(k);
    if (r && r !== current) openRecord(r, { direct: view === "quipu" });
  });
}
start().catch((e) => {
  console.error(e);
  $("#loader-msg").innerHTML = `No se pudieron cargar los datos (${esc(e.message)}). Prueba la <a href="explorador-clasico.html">vista clásica</a>.`;
});
