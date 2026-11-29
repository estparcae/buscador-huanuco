// Presentación: láminas 1920 × 1080 escaladas a la ventana. Flechas, espacio o clic (tercio izquierdo: atrás),
// N: notas, F: pantalla completa. Los oyentes se quitan al salir de la página.
import type {} from "../../vendor/tejido";

const NS = "http://www.w3.org/2000/svg";
function el(tag: string, attrs: Record<string, string | number>, parent?: Element, text?: string) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, String(attrs[k]));
  if (text != null) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
const fmt = (v: number) => String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ".");

/* ---------- modelo QU1001 (mismos datos que el visor: quipu/huanuco.py) ---------- */
// (orden, valor, color Ascher, grupo del modelo)
const PENDANTS: [orden: number, valor: number, color: string, grupo: number][] = [
  [1, 400, "W", 1], [2, 400, "W:KB", 1],
  [3, 150, "KB", 2], [4, 150, "KB", 2], [5, 200, "W", 2], [6, 200, "W", 2],
  [7, 120, "AB", 3], [8, 60, "AB", 3], [9, 120, "AB", 3], [10, 60, "AB", 3], [11, 400, "W", 3], [12, 40, "W", 3],
  [13, 240, "AB", 4], [14, 40, "W", 4], [15, 40, "W", 4], [16, 40, "W", 4], [17, 60, "W", 4], [18, 40, "AB", 4], [19, 40, "W", 4], [20, 40, "W", 4], [21, 40, "W", 4],
  [22, 68, "BL", 5], [23, 40, "GG", 5], [24, 40, "GG", 5],
  [25, 500, "W", 6],
  [26, 500, "W:KB", 7]
  ];
const SUBS: [number, number, string][] = [[3, 10, "BL"], [4, 20, "BL"]];
const SPACING: Record<number, number> = { 1: 2, 2: 4, 3: 2, 4: 3, 5: 6, 6: 2, 7: 0 };
const BLOCK: Record<number, string> = { 1: "est", 2: "est", 6: "est", 3: "loc", 4: "loc", 7: "loc", 5: "oth" };
const RGB: Record<string, string> = { W: "#ffffff", KB: "#38170c", AB: "#a86540", BL: "#919192", GG: "#575e4e" };


function drawModel() {
  const box = document.getElementById("modelo")!;
  const STEP = 50, GAP = 15, TOP = 34, BOT = 318;
  let x = 34, prevG: number | null = null;
  const xs: Record<number, number> = {};
  PENDANTS.forEach((p) => {
    if (prevG !== null) x += STEP + (p[3] !== prevG ? (SPACING[prevG] || 0) * GAP : 0);
    xs[p[0]] = x; prevG = p[3];
  });
  const W = x + 40, H = 470;
  const svg = el("svg", { viewBox: "0 0 " + W + " " + H, "aria-hidden": "true" }, box);
  const defs = el("defs", {}, svg);
  const pat = el("pattern", { id: "p-wkb", patternUnits: "userSpaceOnUse", width: 12, height: 12, patternTransform: "rotate(35)" }, defs);
  el("rect", { width: 12, height: 12, fill: RGB.W! }, pat);
  el("rect", { width: 6, height: 12, fill: RGB.KB! }, pat);
  const fillOf = (c: string) => (c === "W:KB" ? "url(#p-wkb)" : RGB[c] || "#999");
  const TIERS = [66, 156, 244];
  el("line", { x1: 10, x2: W - 10, y1: TOP, y2: TOP, class: "prim" }, svg);
  SUBS.forEach((s) => {
    const x0 = xs[s[0]]!, x1 = x0 + 17;
    el("path", { d: "M" + x0 + " 112 L" + x1 + " 132 L" + x1 + " 236", fill: "none", stroke: RGB[s[2]] || "#999", "stroke-width": 8, "stroke-linecap": "round" }, svg);
    for (let k = 0; k < Math.floor(s[1] / 10); k++) el("circle", { cx: x1, cy: 160 + k * 12, r: 5, class: "knot" }, svg);
    el("text", { x: x1 + 3, y: 264, "text-anchor": "middle", "font-size": 20, class: "mut" }, svg, String(s[1]));
  });
  const groups: Record<number, { xs: number[]; sum: number }> = {};
  PENDANTS.forEach((p) => {
    const cx = xs[p[0]]!, v = p[1];
    el("rect", { x: cx - 6.5, y: TOP, width: 13, height: BOT - TOP, rx: 6.5, fill: fillOf(p[2]), class: "cordo" }, svg);
    const h = Math.floor(v / 100), t = Math.floor((v % 100) / 10), u = v % 10;
    for (let k = 0; k < h; k++) el("circle", { cx, cy: TIERS[0]! + k * 12, r: 5.5, class: "knot" }, svg);
    for (let k = 0; k < t; k++) el("circle", { cx, cy: TIERS[1]! + k * 12, r: 5.5, class: "knot" }, svg);
    if (u) el("rect", { x: cx - 6, y: TIERS[2]! - 4, width: 12, height: 6 + u * 5, rx: 5, class: "knot" }, svg);
    el("text", { x: cx, y: BOT + 32, "text-anchor": "middle", "font-size": 22, "font-weight": 500 }, svg, String(v));
    (groups[p[3]] = groups[p[3]] || { xs: [], sum: 0 }).xs.push(cx);
    groups[p[3]]!.sum += v;
  });
  Object.entries(groups).forEach(([g, G]) => {
    const a = Math.min(...G.xs) - 12, b = Math.max(...G.xs) + 12, m = (a + b) / 2, k = BLOCK[Number(g)] || "oth";
    el("line", { x1: a, x2: b, y1: 372, y2: 372, class: "br-" + k }, svg);
    el("text", { x: m, y: 408, "text-anchor": "middle", "font-size": 26, "font-weight": 700, class: k }, svg, "G" + g);
    el("text", { x: m, y: 438, "text-anchor": "middle", "font-size": 23, class: k === "oth" ? "mut" : "" }, svg, fmt(G.sum));
    if (k === "oth") el("text", { x: m, y: 464, "text-anchor": "middle", "font-size": 19, class: "mut" }, svg, "fuera");
  });
}

export function iniciar() {
  const ctrl = new AbortController(), signal = ctrl.signal;
  const raiz = document.querySelector<HTMLElement>(".pg-presentacion")!;
  drawModel();
  const slides = [...document.querySelectorAll<HTMLElement>(".s")];
  const stage = document.getElementById("stage")!, prog = document.getElementById("prog")!;
  const notas = document.getElementById("notas")!;
  let i = 0;
  slides.forEach((s, j) => { const n = document.createElement("span"); n.className = "num-l"; n.textContent = `${j + 1} / ${slides.length}`; s.appendChild(n); });
  // emblemas: anudados de entrada; se vuelven a anudar al mostrar su lámina
  const tejidos = [...document.querySelectorAll<SVGSVGElement>("svg.tejido")].map((svg) => {
    const c = window.tejer(svg, { loop: true, duracion: 3500, pausa: 6000 }); c.detener(); return c;
  });
  const fit = () => { const k = Math.min(innerWidth / 1920, innerHeight / 1080); stage.style.transform = `translate(-50%, -50%) scale(${k})`; };
  function show(n: number, keepHash = false) {
    i = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((s, j) => s.classList.toggle("on", j === i));
    tejidos.forEach((c) => c.detener());
    const svg = slides[i]!.querySelector<SVGSVGElement>("svg.tejido");
    if (svg && svg._tejido) svg._tejido.reiniciar();
    prog.style.width = ((i + 1) / slides.length) * 100 + "%";
    if (!keepHash) history.replaceState(null, "", "#" + (i + 1));
    const nt = slides[i]!.querySelector("aside.notes");
    document.getElementById("notas-h")!.textContent = "Notas · lámina " + (i + 1);
    document.getElementById("notas-t")!.innerHTML = nt ? nt.innerHTML : "";
  }
  const fromHash = () => { const n = parseInt(location.hash.slice(1), 10); return Number.isFinite(n) ? n - 1 : 0; };

  window.addEventListener("keydown", (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const k = e.key;
    if (["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"].includes(k)) { e.preventDefault(); show(i + 1); }
    else if (["ArrowLeft", "ArrowUp", "PageUp", "Backspace"].includes(k)) { e.preventDefault(); show(i - 1); }
    else if (k === "Home") show(0);
    else if (k === "End") show(slides.length - 1);
    else if (k === "n" || k === "N") notas.hidden = !notas.hidden;
    else if (k === "f" || k === "F") { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(() => {}); }
  }, { signal });
  raiz.addEventListener("click", (e) => {
    if ((e.target as HTMLElement).closest("a, button, #notas")) return;
    show(e.clientX < innerWidth / 3 ? i - 1 : i + 1);
  }, { signal });
  // los controles (salir, progreso, número) aparecen al mover el mouse: la clase va en el contenedor de la presentación
  let t: ReturnType<typeof setTimeout> | undefined;
  window.addEventListener("mousemove", () => { raiz.classList.add("cursor"); clearTimeout(t); t = setTimeout(() => raiz.classList.remove("cursor"), 1500); }, { signal });
  window.addEventListener("hashchange", () => show(fromHash(), true), { signal });
  window.addEventListener("beforeprint", () => tejidos.forEach((c) => c.detener()), { signal });
  window.addEventListener("resize", fit, { signal });
  fit();
  show(fromHash(), true);
  return () => { ctrl.abort(); clearTimeout(t); tejidos.forEach((c) => c.detener()); };
}
