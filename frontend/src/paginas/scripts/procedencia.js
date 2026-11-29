// Portado de plataforma/procedencia.html: se ejecuta cuando el contenido ya está en el DOM.
import { escuchar } from "../../oyentes";
export function iniciar() {
  const __ctrl = new AbortController(), __doc = escuchar(document, __ctrl.signal), __win = escuchar(window, __ctrl.signal);

(function () {
  const NOTAS = {
    KH0494: "Excavado en Incahuasi, «khipu pile» del Sector C; Horizonte Tardío por contexto. Incahuasi cuenta bienes de almacén, no turnos de trabajo. Único de su lote que valida.",
    KH0008: "Sin procedencia en el corpus. Lo distingue de sus mezclas el color, no las sumas.",
    KH0480: "Parte del objeto de Berlín VA 42607 (con KH0479, KH0481 y KH0482), fechado 1450–1550 por el museo: cuenta como un candidato.",
    KH0131: "Solo 11 colgantes.",
    KH0408: "Tiene nueve hermanos de Callango; solo él es evaluable.",
    KH0321: "No es de Santa (corregido en el loop).",
    KH0507: "Específico sin color, pero no resiste la corrección por comparaciones múltiples.",
    KH0583: "El registrador anota que los nudos no se leen en decimal: su puntaje no es interpretable.",
    KH0250: "Solo en los dos métodos de Loren; no pasa sus mezclas ni los modelos permutados.",
    KH0168: "Del mismo lote que KH0123 y KH0466.",
    KH0550: "Único con p de mezcla ≤ 0,05 y p_esp < 0,05 a la vez, solo en el método posicional (q 0,50)."
  };
  const V2 = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321", "KH0507"];
  const CONS = ["KH0250", "KH0480", "KH0168"];

  function parseCSV(text) {
    const rows = []; let row = [], f = "", q = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (q) {
        if (ch === '"') { if (text[i + 1] === '"') { f += '"'; i++; } else q = false; }
        else f += ch;
      } else if (ch === '"') q = true;
      else if (ch === ",") { row.push(f); f = ""; }
      else if (ch === "\n" || ch === "\r") {
        if (ch === "\r" && text[i + 1] === "\n") i++;
        row.push(f); f = ""; if (row.length > 1 || row[0] !== "") rows.push(row); row = [];
      } else f += ch;
    }
    if (f !== "" || row.length) { row.push(f); rows.push(row); }
    const head = rows.shift();
    return rows.map(r => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ""])));
  }
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const who = alias => {
    if (!alias) return "";
    const set = new Set(alias.split(";").map(a => (a.match(/^[A-Z]+/) || [""])[0]));
    return [...set].map(p => p === "AS" ? "Ascher" : p === "UR" ? "Harvard (Urton)" : p).join(" · ");
  };
  const get = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return u.endsWith(".json") ? r.json() : r.text(); });

  Promise.all([
    fetch("/api/registros?filtro=todos").then((r) => { if (!r.ok) throw new Error("/api/registros"); return r.json(); }).then((records) => ({ records })),
    get("/api/datos/ranking_v2.csv"), get("/api/datos/ranking_v3.csv"),
    get("/api/datos/ranking_v31.csv"), get("/api/datos/ranking_loren.csv")
  ]).then(([vis, t2, t3, t31, tl]) => {
    const recs = vis.records.filter(r => r.kh);
    const byKh = Object.fromEntries(recs.map(r => [r.kh, r]));
    const v3 = parseCSV(t3), v31 = parseCSV(t31), lo = parseCSV(tl);
    const tags = {};
    const add = (kh, html, w) => { (tags[kh] = tags[kh] || { list: [], w: 0 }).list.push(html); tags[kh].w += w; };
    V2.forEach(k => add(k, '<span class="src v2">v2</span>', 2));
    v3.filter(r => r.puesto !== "" && +r.puesto <= 10).forEach(r => add(r.kh, `<span class="src">v3 ${r.puesto}.º</span>`, 1));
    v31.filter(r => r.puesto !== "" && +r.puesto <= 10).forEach(r => add(r.kh, `<span class="src">v3.1 ${r.puesto}.º</span>`, 1));
    const metodos = [["global", "global"], ["atributos", "atributos"], ["posicional", "posicional"]];
    metodos.forEach(([m, name]) => {
      lo.filter(r => r["puesto_" + m + "_filtrado"] !== "" && +r["puesto_" + m + "_filtrado"] <= 3)
        .forEach(r => add(r.kh, `<span class="src">Loren ${name} ${r["puesto_" + m + "_filtrado"]}.º</span>`, 1));
    });
    if (!tags.KH0550) add("KH0550", '<span class="src">Loren posicional 2.º</span>', 1);
    CONS.forEach(k => add(k, '<span class="src cons">2 familias</span>', 2));

    const khs = Object.keys(tags).sort((a, b) => tags[b].w - tags[a].w || a.localeCompare(b));
    document.getElementById("prov-body").innerHTML = khs.map(kh => {
      const r = byKh[kh] || {};
      return `<tr>
        <td class="kh">${esc(kh)}<small>${esc(r.qu || "")}</small></td>
        <td><span class="rec">${esc(r.alias || "—")}</span><span class="who">${esc(who(r.alias))}</span></td>
        <td>${esc(r.prov || "—")}</td>
        <td class="inst">${esc(r.mus || "—")}</td>
        <td>${tags[kh].list.join("")}</td>
        <td class="nota">${esc(NOTAS[kh] || "")}</td></tr>`;
    }).join("");

    // instituciones
    const inst = {};
    khs.forEach(kh => { const m = (byKh[kh] || {}).mus || "Sin institución en el corpus"; (inst[m] = inst[m] || []).push(kh); });
    const corpus = {};
    recs.forEach(r => { const m = r.mus || "Sin institución en el corpus"; corpus[m] = (corpus[m] || 0) + 1; });
    const rows = Object.entries(inst).sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0]));
    document.getElementById("inst-body").innerHTML = rows.map(([m, list]) =>
      `<tr><td>${esc(m)}</td><td class="n">${list.length}</td><td class="n">${corpus[m] || 0}</td><td class="mono" style="font-size:12px">${list.map(esc).join(", ")}</td></tr>`).join("");
  }).catch(err => {
    const msg = '<tr><td colspan="6" class="status">No se pudieron leer los datos (' + esc(err.message) + '). Abre la página desde un servidor, por ejemplo python3 -m http.server.</td></tr>';
    document.getElementById("prov-body").innerHTML = msg;
    document.getElementById("inst-body").innerHTML = msg;
  });
})();


  return () => { __ctrl.abort(); };
}
