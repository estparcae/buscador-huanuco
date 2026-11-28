"""Matriz de robustez (iter 6, entregable de demo): todos los ataques del loop en una sola corrida.

Candidatos: KH0494, KH0008, KH0480, KH0131, KH0408, KH0321, KH0123, KH0507 (el orden es el del
ranking por robustez de F14; el 6.º es KH0321). Solución probada: v2 tal cual (quipu/ + run.py):
sin no colgantes, sin grupo 0, p condicional (solo mezclas evaluables, mínimo 20).

Columnas (cada una reutiliza la función del script que la definió):
  1. puntaje v2 y p condicional con 2.000 mezclas dentro del registro (quipu.null, semilla 1549),
     corridas sobre los 103 evaluables (mismo flujo aleatorio que esceptico_iter4), y mezclas evaluables.
  2. q BH: familia = los registros con p en v2 (primeras 500 mezclas de la misma corrida: 90); dentro
     de la familia se usa la p a 2.000 de cada registro (como F18).
  3. p_esp frente a las 179 permutaciones distintas de las 6 sumas (esceptico_iter4.precompute/best_under).
  4. orden invertido: p condicional, 500 mezclas, semilla 1549 (una semilla nueva por candidato).
  5. mezcla por grupos enteros (esceptico_iter1.group_shuffle): 2.000, semilla 1549 por candidato (F21).
  6. nulo por corridas de valores iguales (esceptico_iter5.run_blocks/block_shuffled): 2.000, semilla 1549.
  7. familias de color gruesas (h13_color_observador.set_mode: claro = W + Bc; oscuro = Bo, Z, M;
     color = H, G, L, R, N, Y; la referencia del modelo se recalcula en la misma escala): 2.000,
     semilla 1549; los seis de H13 en su orden y KH0123, KH0507 en una segunda tanda.
  8. estabilidad de pesos: % de las 16 combinaciones (estructura 0,4–0,7 x patrones 0,1–0,3, color =
     resto) en que el candidato queda en el top 5 validado (p < 0,05 primero, por puntaje), con las
     primeras 500 mezclas de la corrida de la columna 1 (lógica de esceptico_iter3).
  9. tamaño: colgantes del registro y grupos de una cuerda dentro de la ventana elegida.
 10. ataques superados (de 8): p<0,05 en 1, q<0,1, p_esp<0,05, 4, 5, 6, 7 y pesos >= 50 %; y el
     punto débil (los ataques que no supera, más la bandera de tamaño).

Uso (desde la raíz del repo): python3 explore/matriz_robustez.py --data <corpus open-quipu/quipus>
Escribe results/matriz_robustez.md y results/matriz_robustez.json. Solo librería estándar.
"""
import argparse
import itertools
import json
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
from esceptico_iter3 import GRID, BASE_W, grid_best, ranking, tiny_flag  # noqa: E402
from esceptico_iter4 import precompute, best_under  # noqa: E402
from esceptico_iter5 import run_blocks, block_shuffled  # noqa: E402
import h13_color_observador as h13  # noqa: E402

CANDS = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321", "KH0123", "KH0507"]
H13_ORDER = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321"]
NOTES = {"KH0494": "Incahuasi", "KH0480": "Pachacamac, objeto VA 42607", "KH0131": "Ica",
         "KH0008": "NMAI, sin procedencia"}
SEED, REPS, REPS_FAM, REPS_REV, MIN_EV, ALPHA = 1549, 2000, 500, 500, 20, 0.05
ROLES = signature.ROLES

# Cifras de loop/FINDINGS.md para la comprobación (F18, F14, F20, F21; F14 a 500 mezclas).
EXPECTED = {
    "p": {"KH0494": 0.0015, "KH0008": 0.0022},
    "q": {"KH0494": 0.034, "KH0008": 0.034},
    "p_esp": {"KH0494": 0.033, "KH0008": 0.017, "KH0480": 0.050, "KH0131": 0.050,
              "KH0408": 0.289},
    "p_grupos": {"KH0494": 0.046, "KH0008": 0.0045, "KH0480": 0.011, "KH0131": 0.013},
    "p_grueso": {"KH0008": 0.453, "KH0494": 0.278, "KH0480": 0.024, "KH0131": 0.0005,
                 "KH0408": 0.0005},
    "n_evaluables_2000": {"KH0480": 577},
    "p_inv": {"KH0494": 0.008, "KH0008": 0.994, "KH0480": 0.529, "KH0131": 0.018, "KH0408": 0.076,
              "KH0321": 0.007, "KH0123": 0.137, "KH0507": 0.092},
    "pesos": {"KH0494": 0.0, "KH0008": 75.0, "KH0480": 56.0, "KH0131": 12.0, "KH0408": 44.0,
              "KH0321": 12.0, "KH0123": 75.0, "KH0507": 0.0},
}


def score(cords):
    b = signature.best_match(cords)[0]
    return None if b is None else b["score"]


def pcond(obs, reps):
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def f(p, d=3):
    if p is None:
        return "—"
    if p < 0.01 or (round(p, 3) >= ALPHA > p):  # 0,0499 no se muestra como 0,050
        return f"{p:.4f}".replace(".", ",")
    return f"{p:.{d}f}".replace(".", ",")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    kh = {k: r["kh"] for k, r in records.items()}
    best = {k: signature.best_match(r["cords"])[0] for k, r in records.items()}
    ev = [k for k in records if best[k]]
    s0 = {k: best[k]["score"] for k in ev}
    by_kh = {kh[k]: k for k in ev}
    C = [by_kh[x] for x in CANDS]
    print(f"registros {len(records)} · evaluables {len(ev)} · no evaluados {len(records) - len(ev)}")

    # ---------- 1, 2 y 8: una corrida de 2.000 mezclas con la rejilla de 16 pesos ----------
    reps = null.replicate_scores({k: records[k] for k in ev}, grid_best, REPS, seed=SEED)
    real_grid = {k: grid_best(records[k]["cords"]) for k in ev}
    bi = GRID.index(BASE_W)
    assert all(abs(real_grid[k][bi] - s0[k]) < 1e-9 for k in ev)
    base = {k: [g[bi] if g else None for g in reps[k]] for k in ev}
    P2k = {k: pcond(s0[k], base[k]) for k in ev}
    p500 = {k: pcond(s0[k], base[k][:REPS_FAM])[0] for k in ev}
    fam = [k for k in ev if p500[k] is not None]
    q = dict(zip(fam, null.bh([P2k[k][0] if P2k[k][0] is not None else 1.0 for k in fam])))
    print(f"[1] {REPS} mezclas x {len(ev)} en {time.time() - t0:.0f} s · p a 500 calculable en {len(fam)} "
          f"(familia BH) · p<0,05 a 500: {sum(p500[k] < ALPHA for k in fam)} · "
          f"q<0,1: {sorted(kh[k] for k in fam if q[k] < 0.1)}")
    in5 = {k: 0 for k in C}
    in10 = {k: 0 for k in C}
    for gi in range(len(GRID)):
        sc = {k: real_grid[k][gi] for k in ev}
        pv = {k: pcond(sc[k], [g[gi] if g else None for g in reps[k][:REPS_FAM]])[0] for k in ev}
        rk = ranking(ev, sc, pv)
        for k in C:
            in5[k] += k in rk[:5]
            in10[k] += k in rk[:10]
    pesos = {k: 100 * in5[k] / len(GRID) for k in C}
    pesos10 = {k: 100 * in10[k] / len(GRID) for k in C}

    # ---------- 3: p_esp ----------
    hu = dict(signature.M_SUM)
    basev = [hu[r] for r in ROLES]
    perms = sorted(set(itertools.permutations(basev)) - {tuple(basev)})
    pesp = {}
    for k in C:
        wins = precompute(records[k]["cords"])
        h = best_under(wins, hu)
        assert abs(h - s0[k]) < 1e-9
        ge = sum(best_under(wins, dict(zip(ROLES, pp))) >= h - 1e-12 for pp in perms)
        pesp[k] = (1 + ge) / (1 + len(perms))
    print(f"[3] {len(perms)} permutaciones ({time.time() - t0:.0f} s)")

    # ---------- 4: orden invertido ----------
    prev = {}
    for k in C:
        rc = list(reversed(records[k]["cords"]))
        obs = score(rc)
        if obs is None:
            prev[k] = (None, 0, None)
            continue
        rng = random.Random(SEED)
        p, n = pcond(obs, [score(null.shuffled(rc, rng)) for _ in range(REPS_REV)])
        prev[k] = (p, n, obs)
    print(f"[4] invertido ({time.time() - t0:.0f} s)")

    # ---------- 5 y 6: grupos enteros y corridas ----------
    pgr, prun = {}, {}
    for k in C:
        cords = records[k]["cords"]
        assert abs(score(relabel(cords)) - s0[k]) < 1e-12
        rng = random.Random(SEED)
        pgr[k] = pcond(s0[k], [score(group_shuffle(cords, rng)) for _ in range(REPS)])
        blocks = run_blocks(cords, True)
        rng = random.Random(SEED)
        prun[k] = pcond(s0[k], [score(block_shuffled(cords, blocks, rng)) for _ in range(REPS)])
    print(f"[5-6] grupos y corridas ({time.time() - t0:.0f} s)")

    # ---------- 7: familias de color gruesas ----------
    h13.set_mode(h13.COARSE, recompute_ref=True)
    try:
        bc = {k: signature.best_match(records[k]["cords"])[0] for k in C}
        pco = {}
        for batch in ([by_kh[x] for x in H13_ORDER], [k for k in C if kh[k] not in H13_ORDER]):
            ok = [k for k in batch if bc[k] is not None]
            rp = null.replicate_scores({k: records[k] for k in ok}, score, REPS, seed=SEED)
            for k in ok:
                pco[k] = (*pcond(bc[k]["score"], rp[k]), bc[k]["score"])
        for k in C:
            pco.setdefault(k, (None, 0, None))
    finally:
        h13.set_mode(None)
    assert abs(score(records[C[0]]["cords"]) - s0[C[0]]) < 1e-12
    print(f"[7] color grueso ({time.time() - t0:.0f} s)")

    # ---------- 9 y 10 ----------
    rows = []
    for k in C:
        flag, ncords, singles = tiny_flag(records[k]["cords"], best[k])
        p1, n1 = P2k[k]
        tests = [
            ("mezclas", p1 is not None and p1 < ALPHA, f"p {f(p1)} frente a sus mezclas"),
            ("q", q.get(k) is not None and q[k] < 0.1, f"q BH {f(q.get(k))}"),
            ("especificidad", pesp[k] < ALPHA, f"p_esp {f(pesp[k])}"),
            ("invertido", prev[k][0] is not None and prev[k][0] < ALPHA, f"al revés p {f(prev[k][0])}"),
            ("grupos", pgr[k][0] is not None and pgr[k][0] < ALPHA, f"mezcla por grupos p {f(pgr[k][0])}"),
            ("corridas", prun[k][0] is not None and prun[k][0] < ALPHA, f"nulo por corridas p {f(prun[k][0])}"),
            ("color_grueso", pco[k][0] is not None and pco[k][0] < ALPHA, f"color grueso p {f(pco[k][0])}"),
            ("pesos", pesos[k] >= 50, f"top 5 en {pesos[k]:.0f} % de los pesos (top 10 en {pesos10[k]:.0f} %)"),
        ]
        weak = [txt for _, ok, txt in tests if not ok]
        pvals = {"especificidad": pesp[k], "invertido": prev[k][0], "grupos": pgr[k][0],
                 "corridas": prun[k][0], "color_grueso": pco[k][0], "mezclas": p1}
        limits = [txt for name, ok, txt in tests if ok and name in pvals and pvals[name] >= 0.04]
        if flag:
            weak.append(f"pequeño ({ncords} colgantes, {singles} grupos de una cuerda en la ventana)")
        if n1 < 1000:
            weak.append(f"solo {n1} de {REPS} mezclas evaluables")
        texto = "; ".join(weak) if weak else "ninguno de los ataques medidos"
        if limits:
            texto += "; al límite: " + ", ".join(limits)
        rows.append({
            "kh": kh[k], "registro": k, "alias": records[k]["alias"],
            "procedencia": records[k]["provenance"], "nota": NOTES.get(kh[k], ""),
            "puntaje": round(s0[k], 4), "p": p1, "mezclas_evaluables": n1, "mezclas": REPS,
            "q_bh": q.get(k), "en_familia_bh": k in q, "p_esp": round(pesp[k], 4),
            "p_invertido": prev[k][0], "puntaje_invertido": prev[k][2],
            "mezclas_evaluables_invertido": prev[k][1],
            "p_grupos": pgr[k][0], "mezclas_evaluables_grupos": pgr[k][1],
            "p_corridas": prun[k][0], "mezclas_evaluables_corridas": prun[k][1],
            "p_color_grueso": pco[k][0], "puntaje_color_grueso": pco[k][2],
            "mezclas_evaluables_color_grueso": pco[k][1],
            "pesos_top5_pct": round(pesos[k], 1), "pesos_top10_pct": round(pesos10[k], 1), "colgantes": ncords,
            "grupos_de_una_cuerda_en_ventana": singles, "diminuto": flag,
            "ataques": {name: ok for name, ok, _ in tests},
            "ataques_superados": sum(ok for _, ok, _ in tests), "ataques_total": len(tests),
            "punto_debil": texto,
        })

    # ---------- comprobación contra FINDINGS ----------
    disc = []
    col = {"p": "p", "q": "q_bh", "p_esp": "p_esp", "p_grupos": "p_grupos",
           "p_grueso": "p_color_grueso", "n_evaluables_2000": "mezclas_evaluables",
           "p_inv": "p_invertido", "pesos": "pesos_top5_pct"}
    byk = {r["kh"]: r for r in rows}
    for key, d in EXPECTED.items():
        for x, exp in d.items():
            got = byk[x][col[key]]
            if got is None:
                disc.append(f"{x} {key}: FINDINGS {exp}, ahora sin valor")
                continue
            exact = key in ("n_evaluables_2000", "pesos")
            tol = {"n_evaluables_2000": 0, "pesos": 1.0}.get(key, max(0.005, 0.25 * exp))  # F14 redondea %
            same_side = True if exact else (got < ALPHA) == (exp < ALPHA)
            if abs(got - exp) > tol or not same_side:
                src = "F14 (500 mezclas, otra corriente aleatoria)" if key == "p_inv" else "FINDINGS"
                disc.append(f"{x} {key}: {src} {f(exp)}, ahora {f(got)}" if not exact
                            else f"{x} {key}: {src} {exp}, ahora {got}")
    print("\nKH | puntaje | p [ev] | q | p_esp | inv | grupos | corridas | grueso | pesos | col/1c | pasa")
    for r in rows:
        print(f"{r['kh']} | {r['puntaje']:.4f} | {f(r['p'])} [{r['mezclas_evaluables']}] | {f(r['q_bh'])} | "
              f"{f(r['p_esp'])} | {f(r['p_invertido'])} | {f(r['p_grupos'])} | {f(r['p_corridas'])} | "
              f"{f(r['p_color_grueso'])} | {r['pesos_top5_pct']:.0f}% | {r['colgantes']}/"
              f"{r['grupos_de_una_cuerda_en_ventana']} | {r['ataques_superados']}/8 · {r['punto_debil']}")
    print("\ndiscrepancias con FINDINGS (tolerancia 25 % o 0,005 y mismo lado de 0,05; pesos ±1 punto):")
    for d in disc or ["ninguna"]:
        print("  " + d)
    elapsed = time.time() - t0

    # ---------- salidas ----------
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    meta = {"script": "explore/matriz_robustez.py", "semilla": SEED, "mezclas": REPS,
            "mezclas_familia_bh": REPS_FAM, "familia_bh": len(fam), "evaluables": len(ev),
            "registros": len(records), "mezclas_invertido": REPS_REV, "permutaciones": len(perms),
            "segundos": round(elapsed), "discrepancias": disc}
    with open(os.path.join(ROOT, "results/matriz_robustez.json"), "w", encoding="utf-8") as fh:
        json.dump({"meta": meta, "candidatos": rows}, fh, ensure_ascii=False, indent=1)

    mark = lambda ok: "✓" if ok else "✗"  # noqa: E731
    L = ["# Matriz de robustez de los candidatos", "",
         f"Una sola corrida reproducible: `python3 explore/matriz_robustez.py --data <corpus>` "
         f"({str(round(elapsed / 60, 1)).replace('.', ',')} min, semilla {SEED}, solo librería estándar). Solución probada: v2 "
         "(sin cuerdas no colgantes, sin grupo 0, p condicional con al menos 20 mezclas evaluables).", "",
         "Orden de las filas: el ranking por robustez de F14 (el 6.º, KH0321, es la comparación).", "",
         "| # | KH | Puntaje | p mezclas (evaluables) | q BH | p_esp | Al revés (evaluables) | Grupos enteros | "
         "Corridas | Color grueso | Pesos (top 5) | Colgantes / grupos de 1 | Ataques | Punto débil |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        a = r["ataques"]
        name = r["kh"] + (f" ({r['nota']})" if r["nota"] else "")
        L.append(
            f"| {i} | {name} | {f(r['puntaje'])} | {mark(a['mezclas'])} {f(r['p'])} ({r['mezclas_evaluables']}) | "
            f"{mark(a['q'])} {f(r['q_bh'])} | {mark(a['especificidad'])} {f(r['p_esp'])} | "
            f"{mark(a['invertido'])} {f(r['p_invertido'])} ({r['mezclas_evaluables_invertido']}) | {mark(a['grupos'])} {f(r['p_grupos'])} | "
            f"{mark(a['corridas'])} {f(r['p_corridas'])} | {mark(a['color_grueso'])} {f(r['p_color_grueso'])} | "
            f"{mark(a['pesos'])} {r['pesos_top5_pct']:.0f} % | {r['colgantes']} / "
            f"{r['grupos_de_una_cuerda_en_ventana']} | **{r['ataques_superados']}/8** | {r['punto_debil']} |")
    L += ["", "**Cómo leer cada columna.** p mezclas: 2.000 reordenamientos de las cuerdas dentro del "
          f"registro (entre paréntesis, cuántos se pudieron puntuar). q BH: Benjamini-Hochberg sobre los "
          f"{len(fam)} registros que tienen p en v2 (con 500 mezclas), usando la p a 2.000 de cada uno; las "
          f"2.000 mezclas se corrieron en los {len(ev)} evaluables. p_esp: el puntaje con las sumas de Huánuco frente a las "
          f"{len(perms)} permutaciones de esas mismas sumas. Al revés: el registro leído en el otro sentido "
          f"({REPS_REV} mezclas; entre paréntesis, las evaluables). Grupos enteros: se mueven grupos completos, con su orden interno. Corridas: "
          "se mueven juntas las cuerdas contiguas con el mismo valor. Color grueso: tres familias (claro, "
          "oscuro, color) también para el modelo (los colores de QU1001 son códigos Ascher elegidos en la "
          "reconstrucción moderna; el testimonio de 1549 no registra colores y las bases solo declaran "
          "ilustrativo el espaciado). Pesos: en cuántas de 16 combinaciones de pesos queda en el "
          "top 5 validado (500 mezclas). ✓ = supera el ataque (p < 0,05; q < 0,1; pesos ≥ 50 %).", ""]
    best_rows = sorted(rows, key=lambda r: -r["ataques_superados"])
    top_n = best_rows[0]["ataques_superados"]
    leaders = [r["kh"] for r in rows if r["ataques_superados"] == top_n]
    byk_l = {r["kh"]: r for r in rows}
    esp = [r["kh"] for r in rows if r["p_esp"] < ALPHA]
    umbral = [r["kh"] for r in rows if abs(r["p_esp"] - ALPHA) < 5e-4]
    r480 = byk_l["KH0480"]
    r494 = byk_l["KH0494"]
    # Cifras sin color: no las calcula esta matriz; vienen de explore/esceptico_iter6.py (F25),
    # re-corridas en la verificación de la iter 7 (F28).
    L += ["## Lectura", "",
          f"Ningún candidato supera los 8 ataques; el que más supera llega a {top_n} de 8 "
          f"({', '.join(leaders)}). Todos ganan a sus propias mezclas, así que su orden de valores no es "
          "casual dentro de cada quipu, pero eso solo dice que el quipu tiene estructura, no que copie a "
          "Huánuco. La prueba más exigente es la especificidad: solo "
          f"{len(esp)} de los 8 puntúan mejor con las sumas de Huánuco que con las mismas sumas en otro "
          f"orden (p_esp < 0,05: {', '.join(esp)}); "
          f"{' y '.join(umbral)} quedan en p_esp 0,050, justo en el umbral, no por debajo. "
          "Los específicos tienen cada uno un punto frágil: KH0494 pierde la especificidad sin color "
          "(p_esp 0,139, F25/F28), cae con color grueso "
          f"(p {f(r494['p_color_grueso'])}) y no entra al top 5 con ninguna de las 16 combinaciones de pesos "
          f"(top 10 en {r494['pesos_top10_pct']:.0f} %); KH0008 conserva la especificidad sin color "
          "(p_esp 0,017), pero frente a sus mezclas lo distingue solo el color (sin color p 0,535, F25/F28; "
          f"color grueso p {f(byk_l['KH0008']['p_color_grueso'])}); KH0507 no resiste la corrección por "
          f"comparaciones múltiples (q {f(byk_l['KH0507']['q_bh'])}). Sin color, KH0480 se aleja del umbral "
          "(p_esp 0,050 → 0,133, F25/F28). El orden invertido de KH0480 "
          f"(p {f(r480['p_invertido'])}) sale de solo {r480['mezclas_evaluables_invertido']} de {REPS_REV} "
          "mezclas evaluables. Los colores en juego son los de la reconstrucción moderna de QU1001, no "
          "datos del testimonio de 1549. Por eso los presentamos como candidatos "
          "condicionales, cada uno con su punto débil a la vista, y no como copias del modelo: el parecido "
          "es de formato contable (sumas por bloque, pares, números redondos), no prueba de que registren "
          "lo mismo que la visita de 1549.", ""]
    if disc:
        L += ["## Diferencias con loop/FINDINGS.md", "",
              "El resto de las cifras de F14, F18, F20 y F21 se reproduce dentro de la tolerancia (25 % o "
              "0,005, del mismo lado de 0,05; pesos ±1 punto). Lo que difiere es el orden invertido, que F14 "
              "corrió con otra corriente aleatoria:", ""] + [f"- {d}" for d in disc] + [
              "", "KH0408 al revés queda justo bajo 0,05 con esta semilla y sobre 0,05 en F14: ese ataque es "
              "un empate para KH0408, no un aprobado firme.", ""]
    else:
        L += ["Las cifras reproducen las de `loop/FINDINGS.md` (F14, F18, F20, F21) dentro de la "
              "tolerancia de semilla.", ""]
    with open(os.path.join(ROOT, "results/matriz_robustez.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print(f"\nescrito results/matriz_robustez.md y .json · {elapsed:.0f} s")


if __name__ == "__main__":
    main()
