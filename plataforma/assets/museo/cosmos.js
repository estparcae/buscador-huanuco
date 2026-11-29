// «Todo el corpus»: cada registro es una luz; en el centro, QU1001 (Huánuco 1549).
// Distancia al centro = 1 − puntaje de la firma; sector = procedencia; altura = número de cuerdas;
// color = color dominante de sus cuerdas; hilos = registros que superan a sus mezclas.
import * as THREE from "three";
import { S, $, esc, fmt, hash, rgbOf, FINAL, isValid, nameOf, SRGB } from "./estado.js";

export const cosmos = { scene: null, points: null, data: [], labels: [], filter: "validados" };
export const COSMOS_HOME = { pos: new THREE.Vector3(8, 44, 86), target: new THREE.Vector3(0, -4, 0) };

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
function htmlLabel(cls, html, pos, onClick) {
  const el = document.createElement(onClick ? "button" : "div");
  if (onClick) { el.type = "button"; el.addEventListener("click", onClick); }
  el.className = "lab " + cls; el.innerHTML = html; el.hidden = true;
  $("#labels").appendChild(el);
  return { el, pos, scene: "cosmos" };
}

export function buildCosmos(open) {
  const Sc = (cosmos.scene = new THREE.Scene());
  Sc.background = new THREE.Color(0x070605);
  Sc.fog = new THREE.FogExp2(0x070605, 0.0042);
  const recs = S.DATA.records;
  const ev = recs.filter((r) => r.m && r.k !== "QU1001");
  const smin = Math.min(...ev.map((r) => r.m.score)), smax = Math.max(...ev.map((r) => r.m.score));
  const radiusOf = (score) => 7 + (1 - (score - smin) / (smax - smin)) * 44;
  const provCount = {};
  recs.forEach((r) => { const p = r.prov || "—"; provCount[p] = (provCount[p] || 0) + 1; });
  const provs = Object.keys(provCount).sort((a, b) => provCount[b] - provCount[a] || a.localeCompare(b));
  const provAngle = {}; provs.forEach((p, i) => { provAngle[p] = i * 2.39996323; });

  const N = recs.length;
  const pos = new Float32Array(N * 3), col = new Float32Array(N * 3), size = new Float32Array(N), kind = new Float32Array(N), vis = new Float32Array(N);
  cosmos.data = recs.map((r, i) => {
    let p;
    if (r.k === "QU1001") p = new THREE.Vector3(0, 0, 0);
    else {
      const a = provAngle[r.prov || "—"] + (hash(r.k, 1) - 0.5) * 0.55;
      const rad = r.m ? radiusOf(r.m.score) + (hash(r.k, 2) - 0.5) * 1.5 : 60 + hash(r.k, 3) * 26;
      const y = (Math.log2(r.cords.length + 1) - 5.5) * 2.6 + (hash(r.k, 4) - 0.5) * 3 * (r.m ? 1 : 2);
      p = new THREE.Vector3(Math.cos(a) * rad, y, Math.sin(a) * rad);
    }
    pos.set([p.x, p.y, p.z], i * 3);
    let c = rgbOf(dominantColor(r)) || new THREE.Color(0.7, 0.68, 0.62);
    const hsl = {}; c.getHSL(hsl);
    c.setHSL(hsl.h, Math.min(1, hsl.s * 1.1 + 0.05), Math.max(0.5, Math.min(0.76, hsl.l + 0.25)));
    const k = r.k === "QU1001" ? 4 : FINAL[r.kh] ? 3 : isValid(r) ? 2 : r.m ? 1 : 0;
    if (k === 4) c = new THREE.Color("#ff6f8f");
    if (k === 0) c.multiplyScalar(0.5);
    col.set([c.r, c.g, c.b], i * 3);
    size[i] = [1.5, 2.3, 3.4, 4.4, 6][k] * (0.85 + Math.min(0.5, Math.log10(r.cords.length + 1) * 0.15));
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
        float tw = kind >= 2.0 ? 1.0 + 0.15 * sin(uTime * 2.0 + position.x * 0.7 + position.z) : 1.0;
        float hi = (abs(id - uHover) < 0.5 || abs(id - uSel) < 0.5) ? 1.9 : 1.0;
        gl_PointSize = size * tw * hi * uScale / -mv.z;
        gl_Position = projectionMatrix * mv;
        vC = color * (hi > 1.0 ? 1.4 : 1.0); vA = mix(0.1, 1.0, vis);
      }`,
    fragmentShader: `uniform sampler2D uTex; varying vec3 vC; varying float vA;
      void main() { vec4 t = texture2D(uTex, gl_PointCoord); gl_FragColor = vec4(vC * t.rgb, t.a * vA); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  });
  cosmos.points = new THREE.Points(geo, mat);
  Sc.add(cosmos.points);

  const tp = [], tc = [], accent = new THREE.Color("#ff6f8f");
  cosmos.data.forEach((d) => {
    if (d.kind < 2 || d.kind === 4) return;
    const p = d.pos, ctrl = p.clone().multiplyScalar(0.45).add(new THREE.Vector3(0, 10 + p.length() * 0.15, 0));
    const pts = new THREE.QuadraticBezierCurve3(new THREE.Vector3(), ctrl, p).getPoints(40), strong = d.kind === 3 ? 0.9 : 0.4;
    for (let i = 0; i < pts.length - 1; i++) {
      tp.push(pts[i].x, pts[i].y, pts[i].z, pts[i + 1].x, pts[i + 1].y, pts[i + 1].z);
      for (const t of [i / 40, (i + 1) / 40]) { const c = accent.clone().lerp(d.color, t).multiplyScalar(strong * (0.3 + 0.7 * Math.sin(Math.PI * t))); tc.push(c.r, c.g, c.b); }
    }
  });
  const tg = new THREE.BufferGeometry();
  tg.setAttribute("position", new THREE.Float32BufferAttribute(tp, 3));
  tg.setAttribute("color", new THREE.Float32BufferAttribute(tc, 3));
  Sc.add(new THREE.LineSegments(tg, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false })));

  const ringMat = new THREE.LineBasicMaterial({ color: 0x2b2620, transparent: true, opacity: 0.9 });
  cosmos.labels = [];
  [0.7, 0.6, 0.5, 0.4].forEach((s) => {
    if (s < smin || s > smax) return;
    const r = radiusOf(s), pts = [];
    for (let i = 0; i <= 160; i++) { const a = (i / 160) * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r)); }
    Sc.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), ringMat));
    cosmos.labels.push(htmlLabel("ring", fmt(s, 1), new THREE.Vector3(r * 0.7071, 0.6, r * 0.7071)));
  });
  const outer = []; for (let i = 0; i <= 200; i++) { const a = (i / 200) * Math.PI * 2; outer.push(new THREE.Vector3(Math.cos(a) * 57, 0, Math.sin(a) * 57)); }
  Sc.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(outer), new THREE.LineDashedMaterial({ color: 0x1f1b17, dashSize: 1.2, gapSize: 1.4 })).computeLineDistances());
  cosmos.labels.push(htmlLabel("ring", "sin evaluar", new THREE.Vector3(-57 * 0.7071, 0.6, -57 * 0.7071)));

  const sp = [];
  for (let i = 0; i < 2200; i++) {
    const u = Math.random() * 2 - 1, a = Math.random() * Math.PI * 2, r = 380 + Math.random() * 500;
    sp.push(Math.sqrt(1 - u * u) * Math.cos(a) * r, u * r * 0.6, Math.sqrt(1 - u * u) * Math.sin(a) * r);
  }
  const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.Float32BufferAttribute(sp, 3));
  Sc.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: 0x6b6458, size: 1.3, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.6 })));

  cosmos.data.filter((d) => d.kind >= 3).forEach((d) => {
    const html = d.kind === 4 ? `<b>Huánuco 1549</b><small>la pieza de referencia</small>` : `<b>${esc(nameOf(d.rec))}</b><small>${esc(d.rec.prov || "sin procedencia")}</small>`;
    cosmos.labels.push(htmlLabel(d.kind === 4 ? "model" : "fin", html, d.pos.clone().add(new THREE.Vector3(0, d.kind === 4 ? 2.6 : 1.6, 0)), () => open(d.rec)));
  });
}
export function applyFilter() {
  const vis = cosmos.points.geometry.attributes.vis, f = cosmos.filter;
  cosmos.data.forEach((d, i) => {
    const r = d.rec;
    vis.array[i] = r.k === "QU1001" || f === "todos" || (f === "evaluados" && r.m) || (f === "validados" && isValid(r)) ? 1 : 0;
  });
  vis.needsUpdate = true;
}
