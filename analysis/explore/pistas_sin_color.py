"""Pistas sin color (iter 7, Explorador B): KH0507, KH0164 y KH0104 · sensibilidad declarada.

No reemplaza la solución v2. F25 (esceptico_iter6.py) mostró que sin color solo KH0507 supera sus
mezclas y es específico de Huánuco, y que entre los validados nuevos sin color son específicos
KH0164 (Ocucaje) y KH0104 (sin procedencia). Aquí se les pasa la misma matriz de 8 ataques de
explore/matriz_robustez.py, pero en la variante SIN COLOR ESTRICTA:

  sin color estricta  estructura 0,67 · patrones 0,33 (solo los 4 rasgos que no usan color: pares,
                      alternancia, redondos, subsidiarias; sin 'series3' ni 'mezcla_extremos') · color 0.
  (se logra parcheando signature.W_* y signature.M_FEATS en tiempo de ejecución; quipu/ no se toca)

Criterio declarado antes de correr (STATE.md, iter 7): un registro merece mencionarse en el pitch como
«candidato sin color» si en la variante estricta supera >= 6 de 8 ataques Y tiene q < 0,1 (BH sobre los
registros con p en esa variante: 90).

Ataques (mismos que matriz_robustez.py, en la variante estricta):
  1. p condicional con 2.000 mezclas dentro del registro (quipu.null, semilla 1549, mismo flujo
     aleatorio que matriz_robustez: los 103 evaluables en el mismo orden).
  2. q BH: familia = registros con p a 500 (90); dentro, la p a 2.000 de cada uno.
  3. p_esp frente a las 179 permutaciones de las 6 sumas (esceptico_iter4.precompute/best_under,
     con los pesos de la variante parcheados).
  4. orden invertido: 500 mezclas, semilla 1549 por candidato.
  5. mezcla por grupos enteros (esceptico_iter1.group_shuffle): 2.000, semilla 1549.
  6. nulo por corridas de valores iguales (esceptico_iter5): 2.000, semilla 1549.
  7. en lugar de «color grueso» (que no tiene sentido sin color): «variante sin color normal»
     (0,67 / 0,33 / 0 con los 6 rasgos de patrones, incluidos los dos que usan color), p con las
     mismas 2.000 mezclas de la columna 1.
  8. pesos: % de 16 combinaciones en que queda en el top 5 validado (p < 0,05 primero, por puntaje;
     500 mezclas). Rejilla sin color: (s, p) de esceptico_iter3 (s 0,4–0,7 x p 0,1–0,3) renormalizados
     a s + p = 1, color 0.
Para comparar se corren también los 8 ataques en v2 (con color; columna 7 = color grueso de H13,
2.000 mezclas por candidato con semilla 1549, una corrida por registro: puede diferir de
matriz_robustez, que corrió KH0507 en tanda con KH0123).

Escribe results/fichas/sin_color_<KH>.md (ventana de la variante estricta, con fichas.py). Uso (desde la raíz): python3 explore/pistas_sin_color.py --data <corpus>
Solo librería estándar.
"""
import argparse
import csv
import itertools
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from quipu import load, null, signature  # noqa: E402
from esceptico_iter1 import group_shuffle, relabel  # noqa: E402
from esceptico_iter3 import GRID, BASE_W, ranking, tiny_flag  # noqa: E402
from esceptico_iter4 import precompute, best_under  # noqa: E402
from esceptico_iter5 import run_blocks, block_shuffled  # noqa: E402
import h13_color_observador as h13  # noqa: E402
import fichas  # noqa: E402

CANDS = ["KH0507", "KH0164", "KH0104"]
SEED, REPS, REPS_FAM, REPS_REV, MIN_EV, ALPHA = 1549, 2000, 500, 500, 20, 0.05
ROLES = signature.ROLES
ORIG_FEATS = dict(signature.M_FEATS)
COLOR_FEATS = ("series3", "mezcla_extremos")
STRICT_FEATS = {k: v for k, v in ORIG_FEATS.items() if k not in COLOR_FEATS}
VARS = {
    "v2": ((0.5, 0.25, 0.25), ORIG_FEATS),
    "sin_color_estricta": ((0.67, 0.33, 0.0), STRICT_FEATS),
    "sin_color_normal": ((0.67, 0.33, 0.0), ORIG_FEATS),
}
GRID_SC = [(round(s / (s + p), 6), round(p / (s + p), 6), 0.0) for s, p, _ in GRID]
BI = GRID.index(BASE_W)


def set_var(name):
    (signature.W_STRUCT, signature.W_PATTERN, signature.W_COLOR), signature.M_FEATS = VARS[name]


def score(cords):
    b = signature.best_match(cords)[0]
    return None if b is None else b["score"]


def pcond(obs, reps):
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def pat(feats, keys):
    return 1 - sum(abs(feats[k] - ORIG_FEATS[k]) for k in keys) / len(keys)


def comps(cords):
    """(estructura, patrones 6 rasgos, patrones 4 rasgos, color) por ventana completa."""
    groups = signature.groups_of(cords)
    out = []
    for layout, assign, others in signature.windows(groups):
        r = signature.score_window(cords, groups, layout, assign, others)
        if r is not None:
            out.append((r["estructura"], pat(r["feats"], ORIG_FEATS), pat(r["feats"], STRICT_FEATS), r["color"]))
    return out


def vector(cords, full_grid):
    """[v2 base, estricta base, normal base] + (rejilla v2 16 + rejilla estricta 16 si full_grid)."""
    cs = comps(cords)
    if not cs:
        return None
    out = [max(.5 * a + .25 * b + .25 * d for a, b, c, d in cs),
           max(.67 * a + .33 * c for a, b, c, d in cs),
           max(.67 * a + .33 * b for a, b, c, d in cs)]
    if full_grid:
        out += [max(s * a + p * b + w * d for a, b, c, d in cs) for s, p, w in GRID]
        out += [max(s * a + p * c for a, b, c, d in cs) for s, p, _ in GRID_SC]
    return out


def f(p, d=3):
    if p is None:
        return "—"
    if p < 0.01 or (round(p, 3) >= ALPHA > p):
        return f"{p:.4f}".replace(".", ",")
    return f"{p:.{d}f}".replace(".", ",")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    t0 = time.time()
    db = os.path.join(args.data, "medium/quipus.sqlite")
    records, _ = load.load(db)
    full, _ = load.load(db, exclude_non_pendants=False, drop_group_zero=False)
    kh = {k: r["kh"] for k, r in records.items()}
    set_var("v2")
    real = {k: vector(r["cords"], True) for k, r in records.items()}
    ev = [k for k in records if real[k]]
    by_kh = {kh[k]: k for k in ev}
    C = [by_kh[x] for x in CANDS]
    print(f"registros {len(records)} · evaluables {len(ev)} · no evaluados {len(records) - len(ev)}")
    # verificación de la descomposición contra signature parcheado
    for name, idx in (("v2", 0), ("sin_color_estricta", 1), ("sin_color_normal", 2)):
        set_var(name)
        bad = sum(abs(score(records[k]["cords"]) - real[k][idx]) > 1e-9 for k in ev)
        print(f"verificación {name}: {bad} discrepancias con signature.best_match parcheado")
    set_var("v2")

    # metadatos de la edición Large (okr_khipu_main.csv) para las fichas
    meta = {}
    mp = os.path.join(args.data, "large/csv/okr_khipu_main.csv")
    if os.path.exists(mp):
        for r in csv.DictReader(open(mp, encoding="utf-8-sig", errors="replace")):
            if r.get("OKR_NUM") in CANDS:
                meta[r["OKR_NUM"]] = r

    # ---------- 1, 2, 7 (normal) y 8: una corrida de 2.000 mezclas, mismo flujo que matriz ----------
    n_ev = len(ev)
    calls = [0]

    def fn(cords):
        i = calls[0] // n_ev
        calls[0] += 1
        return vector(cords, i < REPS_FAM)

    reps = null.replicate_scores({k: records[k] for k in ev}, fn, REPS, seed=SEED)
    print(f"[1] {REPS} mezclas x {n_ev} en {time.time() - t0:.0f} s")
    P, Q, FAM = {}, {}, None
    for idx, name in ((0, "v2"), (1, "sin_color_estricta"), (2, "sin_color_normal")):
        P[name] = {k: pcond(real[k][idx], [r[idx] if r else None for r in reps[k]]) for k in ev}
        p500 = {k: pcond(real[k][idx], [r[idx] if r else None for r in reps[k][:REPS_FAM]])[0] for k in ev}
        fam = [k for k in ev if p500[k] is not None]
        FAM = fam if FAM is None else FAM
        assert fam == FAM
        Q[name] = dict(zip(fam, null.bh([P[name][k][0] if P[name][k][0] is not None else 1.0 for k in fam])))
        print(f"   {name}: familia BH {len(fam)} · p<0,05 (2.000) {sum(P[name][k][0] is not None and P[name][k][0] < ALPHA for k in fam)}"
              f" · q<0,1: {sorted(kh[k] for k in fam if Q[name][k] < 0.1)}")
    # pesos
    pesos = {"v2": {k: 0 for k in C}, "sin_color_estricta": {k: 0 for k in C}}
    pesos10 = {"v2": {k: 0 for k in C}, "sin_color_estricta": {k: 0 for k in C}}
    for name, off in (("v2", 3), ("sin_color_estricta", 3 + len(GRID))):
        for gi in range(len(GRID)):
            j = off + gi
            sc = {k: real[k][j] for k in ev}
            pv = {k: pcond(sc[k], [r[j] if r else None for r in reps[k][:REPS_FAM]])[0] for k in ev}
            rk = ranking(ev, sc, pv)
            for k in C:
                pesos[name][k] += k in rk[:5]
                pesos10[name][k] += k in rk[:10]
        for k in C:
            pesos[name][k] *= 100 / len(GRID)
            pesos10[name][k] *= 100 / len(GRID)
    assert all(abs(real[k][3 + BI] - real[k][0]) < 1e-9 for k in ev)

    # ---------- 3-7 por variante ----------
    hu = dict(signature.M_SUM)
    basev = [hu[r] for r in ROLES]
    perms = sorted(set(itertools.permutations(basev)) - {tuple(basev)})
    res = {}
    for name in ("sin_color_estricta", "v2"):
        set_var(name)
        idx = 0 if name == "v2" else 1
        out = {}
        for k in C:
            cords = records[k]["cords"]
            s0 = real[k][idx]
            wins = precompute(cords)
            h = best_under(wins, hu)
            assert abs(h - s0) < 1e-9
            ge = sum(best_under(wins, dict(zip(ROLES, pp))) >= h - 1e-12 for pp in perms)
            pesp = (1 + ge) / (1 + len(perms))
            rc = list(reversed(cords))
            obs = score(rc)
            if obs is None:
                pinv = (None, 0)
            else:
                rng = random.Random(SEED)
                pinv = pcond(obs, [score(null.shuffled(rc, rng)) for _ in range(REPS_REV)])
            assert abs(score(relabel(cords)) - s0) < 1e-12
            rng = random.Random(SEED)
            pgr = pcond(s0, [score(group_shuffle(cords, rng)) for _ in range(REPS)])
            blocks = run_blocks(cords, True)
            rng = random.Random(SEED)
            prun = pcond(s0, [score(block_shuffled(cords, blocks, rng)) for _ in range(REPS)])
            if name == "v2":
                h13.set_mode(h13.COARSE, recompute_ref=True)
                try:
                    bc = score(cords)
                    rng_reps = null.replicate_scores({k: records[k]}, score, REPS, seed=SEED)[k]
                    p7 = pcond(bc, rng_reps) if bc is not None else (None, 0)
                finally:
                    h13.set_mode(None)
                    set_var("v2")
                lab7 = "color grueso"
            else:
                p7 = P["sin_color_normal"][k]
                lab7 = "sin color normal"
            best = signature.best_match(cords)[0]
            flag, ncords, singles = tiny_flag(cords, best)
            lo, hi = best["span"]
            p1, n1 = P[name][k]
            q = Q[name].get(k)
            pw = pesos[name][k]
            tests = [
                ("mezclas", p1 is not None and p1 < ALPHA, f"p {f(p1)} frente a sus mezclas"),
                ("q", q is not None and q < 0.1, f"q BH {f(q)}"),
                ("especificidad", pesp < ALPHA, f"p_esp {f(pesp)}"),
                ("invertido", pinv[0] is not None and pinv[0] < ALPHA, f"al revés p {f(pinv[0])}"),
                ("grupos", pgr[0] is not None and pgr[0] < ALPHA, f"mezcla por grupos p {f(pgr[0])}"),
                ("corridas", prun[0] is not None and prun[0] < ALPHA, f"nulo por corridas p {f(prun[0])}"),
                ("col7", p7[0] is not None and p7[0] < ALPHA, f"{lab7} p {f(p7[0])}"),
                ("pesos", pw >= 50, f"top 5 en {pw:.0f} % de los pesos (top 10 en {pesos10[name][k]:.0f} %)"),
            ]
            weak = [t for _, ok, t in tests if not ok]
            if flag:
                weak.append(f"pequeño ({ncords} colgantes, {singles} grupos de una cuerda en la ventana)")
            if n1 < 1000:
                weak.append(f"solo {n1} de {REPS} mezclas evaluables")
            ngroups = len(best["assign"]) + len(best["others"])
            out[kh[k]] = {
                "puntaje": round(s0, 4), "p": p1, "mezclas_evaluables": n1, "q_bh": q, "p_esp": round(pesp, 4),
                "p_invertido": pinv[0], "evaluables_invertido": pinv[1], "p_grupos": pgr[0],
                "evaluables_grupos": pgr[1], "p_corridas": prun[0], "evaluables_corridas": prun[1],
                "col7": lab7, "p_col7": p7[0], "evaluables_col7": p7[1],
                "pesos_top5_pct": round(pw, 1), "pesos_top10_pct": round(pesos10[name][k], 1),
                "ataques": {n: ok for n, ok, _ in tests}, "ataques_superados": sum(ok for _, ok, _ in tests),
                "punto_debil": "; ".join(weak) or "ninguno",
                "colgantes": ncords, "grupos_de_una_cuerda_en_ventana": singles, "diminuto": flag,
                "ventana": {"disposicion": best["layout"], "grupos": ngroups, "cuerdas": hi - lo + 1,
                            "desde": cords[lo]["order"], "hasta": cords[hi]["order"],
                            "sumas": [best["sums"][r] for r in ROLES],
                            "coinciden": sum(c["coincide"] for c in signature.categories(best))},
                "candidato_sin_color": None,
            }
            if name == "sin_color_estricta":
                o = out[kh[k]]
                o["candidato_sin_color"] = o["ataques_superados"] >= 6 and q is not None and q < 0.1
        res[name] = out
        print(f"[3-7] {name} ({time.time() - t0:.0f} s)")
    set_var("v2")

    # ---------- tabla ----------
    for name in ("sin_color_estricta", "v2"):
        print(f"\n== {name} ==\nKH | puntaje | p [ev] | q | p_esp | inv | grupos | corridas | col7 | pesos | col/1c (ventana) | pasa")
        for x in CANDS:
            r = res[name][x]
            w = r["ventana"]
            print(f"{x} | {r['puntaje']:.4f} | {f(r['p'])} [{r['mezclas_evaluables']}] | {f(r['q_bh'])} | {f(r['p_esp'])} | "
                  f"{f(r['p_invertido'])} [{r['evaluables_invertido']}] | {f(r['p_grupos'])} | {f(r['p_corridas'])} | "
                  f"{r['col7']} {f(r['p_col7'])} | {r['pesos_top5_pct']:.0f}% | {r['colgantes']}/{r['grupos_de_una_cuerda_en_ventana']} "
                  f"({w['grupos']} grupos, {w['cuerdas']} cuerdas) | {r['ataques_superados']}/8 · {r['punto_debil']}")
    print("\nveredicto (>= 6/8 en la estricta y q < 0,1):")
    for x in CANDS:
        r = res["sin_color_estricta"][x]
        print(f"  {x}: {'SÍ' if r['candidato_sin_color'] else 'NO'} ({r['ataques_superados']}/8, q {f(r['q_bh'])})")

    # ---------- fichas (ventana de la variante estricta) ----------
    set_var("sin_color_estricta")
    by_kh_all = {r["kh"]: r for r in records.values()}
    full_kh = {r["kh"]: r for r in full.values()}
    alias_extra = {"KH0507": "«Quipu del Maní» (apodo en las notas de okr_khipu_main.csv)"}

    def lectura_sc(x, best):
        r, v = res["sin_color_estricta"][x], res["v2"][x]
        m = sum(c["coincide"] for c in signature.categories(best))
        disp = "la de la ficha [1 2][3 4](otros)[6][7]" if best["layout"] == "modelo" else \
            "dos bloques contiguos [1 2 6][3 4 7], no la de la ficha"
        return (f"1. Sin color, en {m} de 6 grupos la proporción queda a ±5 puntos de QU1001 (componente de "
                f"proporciones {fichas.dec(best['proporcion'])}); disposición: {disp}. Parecido de forma, no lectura.\n"
                f"2. Variante sin color estricta: {r['ataques_superados']}/8 ataques (q {f(r['q_bh'])}, p_esp "
                f"{f(r['p_esp'])}); con color (v2): {v['ataques_superados']}/8 (p {f(v['p'])}, p_esp {f(v['p_esp'])}).\n"
                f"3. Punto débil (sin color): {r['punto_debil']}.")

    orig_lectura, orig_col = fichas.lectura, fichas.fmt_col
    fichas.lectura = lectura_sc
    fichas.fmt_col = lambda c: orig_col(c).replace("|", "\\|")  # códigos con «|» rompen la tabla
    os.makedirs(fichas.OUT, exist_ok=True)
    try:
        for x in CANDS:
            r, v = res["sin_color_estricta"][x], res["v2"][x]
            fichas.NOTES[x] = {"estado": f"Pista sin color (sensibilidad declarada, F25): {r['ataques_superados']}/8 "
                                         f"ataques en la variante sin color estricta; "
                                         f"{'cumple' if r['candidato_sin_color'] else 'no cumple'} el criterio de "
                                         f"«candidato sin color» (>= 6/8 y q < 0,1).",
                               "fuerte": "", "debil": ""}
            md, best, _ = fichas.sheet(x, by_kh_all[x], full_kh[x])
            md = md.replace("## Mejor ventana (solución v2)",
                            "## Mejor ventana (variante sin color estricta: estructura 0,67, patrones 0,33 sin "
                            "rasgos de color, color 0; el componente de color se muestra pero pesa 0)")
            m = meta.get(x, {})
            extra = [f"| Número de museo (Large) | {m.get('MUSEUM_NUM') or 'sin dato'} |",
                     f"| Investigador (Large) | {m.get('INVESTIGATOR_NUM') or 'sin dato'} |"]
            if x in alias_extra:
                extra.insert(0, f"| Apodo | {alias_extra[x]} |")
            notes = (m.get("NOTES") or "").strip()
            lines = md.split("\n")
            pos = next(i for i, ln in enumerate(lines) if ln.startswith("| Registrador")) + 1
            lines[pos:pos] = extra
            md = "\n".join(lines)
            att = ["## Ataques (variante sin color estricta frente a v2)", "",
                   "| Ataque | Sin color estricta | v2 (con color) |", "|---|---|---|"]
            rows = [("Puntaje", lambda d: f(d["puntaje"], 4)),
                    ("p mezclas (2.000; evaluables)", lambda d: f"{f(d['p'])} ({d['mezclas_evaluables']})"),
                    ("q BH (familia 90)", lambda d: f(d["q_bh"])),
                    ("p_esp (179 permutaciones)", lambda d: f(d["p_esp"])),
                    ("Al revés (500)", lambda d: f"{f(d['p_invertido'])} ({d['evaluables_invertido']})"),
                    ("Grupos enteros (2.000)", lambda d: f(d["p_grupos"])),
                    ("Corridas (2.000)", lambda d: f(d["p_corridas"])),
                    ("Col. 7", lambda d: f"{d['col7']}: {f(d['p_col7'])}"),
                    ("Pesos (top 5 / top 10)", lambda d: f"{d['pesos_top5_pct']:.0f} % / {d['pesos_top10_pct']:.0f} %"),
                    ("Ataques superados", lambda d: f"**{d['ataques_superados']}/8**")]
            for lab, fn_ in rows:
                att.append(f"| {lab} | {fn_(r)} | {fn_(v)} |")
            w = r["ventana"]
            att += ["", f"Tamaño: {r['colgantes']} colgantes; ventana sin color de {w['grupos']} grupos y "
                        f"{w['cuerdas']} cuerdas ({w['desde']}–{w['hasta']}); {r['grupos_de_una_cuerda_en_ventana']} "
                        f"grupos de una cuerda" + (" · **bandera de tamaño**" if r["diminuto"] or w["cuerdas"] < 20 else "") + ".", ""]
            if notes:
                att += ["## Notas del registro (okr_khipu_main.csv, edición Large, citadas tal cual)", "",
                        "> " + notes.replace("\n", "\n> "), ""]
            md = md.replace("## Lectura", "\n".join(att) + "\n## Lectura")
            path = os.path.join(fichas.OUT, f"sin_color_{x}.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(md)
            print(f"escrito {os.path.relpath(path, ROOT)}")
    finally:
        fichas.lectura, fichas.fmt_col = orig_lectura, orig_col
        set_var("v2")

    print(f"\ntiempo total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
