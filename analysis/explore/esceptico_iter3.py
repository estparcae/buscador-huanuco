"""Escéptico · iteración 3: intenta romper los 13 validados de la solución v2.

Solución probada: la de quipu/ + run.py (v2): sin cuerdas no colgantes, sin grupo 0,
p condicional (solo mezclas evaluables, mínimo 20), 500 mezclas, semilla 1549.

Ataques (criterios declarados antes de correr; todos con p condicional, mínimo 20 evaluables):
  (a) orden invertido (sensibilidad; la convención es el orden registrado): pasa si el
      registro leído al revés tiene p condicional < 0,05 (500 mezclas, semilla 1549).
  (b) rejilla de 16 pesos (estructura 0,4–0,7 x patrones 0,1–0,3, color = resto); en cada
      combinación se recalcula puntaje, p condicional y ranking validado (p<0,05 primero,
      por puntaje). Pasa si queda en el top 10 validado en >= 75 % de las combinaciones.
      Se informa también el % en el top 5.
  (c) nulo por grupos enteros (cada grupo con su orden interno; 500 réplicas, semilla 4242):
      pasa si p condicional < 0,05.
  (d) z frente a sus propias mezclas (semilla 1549): pasa si queda en el top 10 por z entre
      todos los registros con p calculable. Se informa además el puesto entre los 13 validados.
  (e) semillas 1549, 7 y 2026 (500 mezclas cada una): pasa si p condicional < 0,05 con las 3.
  (f) especificidad de Huánuco: puntaje Huánuco frente a las 179 permutaciones distintas de las
      6 sumas de grupo (sin la identidad); p_esp = (1 + #controles >= Huánuco) / 180.
      Pasa si p_esp < 0,05.
  (g) bandera de registro diminuto (no cuenta en el veredicto): < 20 colgantes, o la ventana
      elegida tiene >= 4 grupos de una sola cuerda (roles + grupos «otros» dentro de la ventana).
  Veredicto con (a)–(f): CONFIRMADO >= 4, DÉBIL 2–3, RECHAZADO <= 1.
  Ranking por robustez: (#ataques que pasa desc, p_esp asc, puntaje desc).

Para (b) los pesos se cambian en tiempo de ejecución (monkeypatch de signature.W_*), y para (f)
las sumas con signature.set_model_sums; ambos se restauran. No modifica quipu/, run.py ni results/.

Uso (desde la raíz del repo): python3 explore/esceptico_iter3.py --data <corpus open-quipu/quipus>
Solo librería estándar.
"""
import argparse
import itertools
import os
import random
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from quipu import load, null, signature  # noqa: E402
from esceptico_iter1 import group_shuffle, relabel  # noqa: E402

VALIDATED = ["KH0008", "KH0358", "KH0123", "KH0536", "KH0480", "KH0168", "KH0321",
             "KH0408", "KH0443", "KH0494", "KH0131", "KH0081", "KH0507"]
V2_TOP5 = ["KH0008", "KH0358", "KH0123", "KH0536", "KH0480"]
V2_SIXTH = "KH0168"
COMPOSITE = {"KH0480": "objeto compuesto VA 42607 con KH0479, KH0481, KH0482 (F9)"}
SEEDS = (1549, 7, 2026)
MIN_EV = 20
ALPHA = 0.05
WS = [0.4, 0.5, 0.6, 0.7]
WP = [0.1, 0.2, 0.25, 0.3]
GRID = [(s, p, round(1 - s - p, 4)) for s in WS for p in WP]
BASE_W = (0.5, 0.25, 0.25)
ROLES = signature.ROLES


def score(cords):
    return (signature.best_match(cords)[0] or {}).get("score")


def pcond(obs, reps):
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def window_components(cords):
    groups = signature.groups_of(cords)
    out = []
    for layout, assign, others in signature.windows(groups):
        r = signature.score_window(cords, groups, layout, assign, others)
        if r is not None:
            out.append((r["estructura"], r["patrones"], r["color"]))
    return out


def grid_best(cords):
    comps = window_components(cords)
    if not comps:
        return None
    return [max(s * a + p * b + c * d for a, b, d in comps) for (s, p, c) in GRID]


def set_weights(w):
    """Monkeypatch de los pesos de la firma; devuelve los anteriores."""
    old = (signature.W_STRUCT, signature.W_PATTERN, signature.W_COLOR)
    signature.W_STRUCT, signature.W_PATTERN, signature.W_COLOR = w
    return old


def ranking(keys, sc, pv):
    """p<0,05 primero por puntaje; luego con p >= 0,05; luego sin p."""
    raw = sorted(keys, key=lambda k: -sc[k])
    a = [k for k in raw if pv.get(k) is not None and pv[k] < ALPHA]
    b = [k for k in raw if pv.get(k) is not None and pv[k] >= ALPHA]
    c = [k for k in raw if pv.get(k) is None]
    return a + b + c


def precompute(cords):
    groups = signature.groups_of(cords)
    out = []
    for layout, assign, others in signature.windows(groups):
        r = signature.score_window(cords, groups, layout, assign, others)
        if r is None:
            continue
        fixed = r["score"] - signature.W_STRUCT * (0.55 * r["proporcion"] + 0.1 * r["exactos"])
        sums = [r["sums"][x] for x in ROLES]
        out.append((fixed, sums, sum(sums)))
    return out


def best_under(wins, model):
    m = [model[r] for r in ROLES]
    mt = sum(m)
    mp = [v / mt for v in m]
    best = None
    for fixed, sums, tot in wins:
        prop = 1 - 0.5 * sum(abs(s / tot - q) for s, q in zip(sums, mp))
        exact = sum(s == v for s, v in zip(sums, m)) / 6
        sc = fixed + signature.W_STRUCT * (0.55 * prop + 0.1 * exact)
        if best is None or sc > best:
            best = sc
    return best


def tiny_flag(cords, best):
    groups = best["groups"]
    idx = list(best["assign"].values()) + list(best["others"])
    singles = sum(1 for i in idx if groups[i]["n"] == 1)
    small = len(cords) < 20
    return small or singles >= 4, len(cords), singles


def fmt(p):
    return "—" if p is None else f"{p:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=500)
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    kh = {k: r["kh"] for k, r in records.items()}
    best = {k: signature.best_match(r["cords"])[0] for k, r in records.items()}
    ev = [k for k in records if best[k]]
    s0 = {k: best[k]["score"] for k in ev}
    by_kh = {kh[k]: k for k in ev}
    V = [by_kh[x] for x in VALIDATED]
    print(f"registros {len(records)} · evaluables {len(ev)} · no evaluados {len(records) - len(ev)}")

    # ---- pasada principal: semilla 1549, rejilla de pesos, todos los evaluables ----
    sub = {k: records[k] for k in ev}
    reps_grid = null.replicate_scores(sub, grid_best, args.reps, seed=SEEDS[0])
    real_grid = {k: grid_best(records[k]["cords"]) for k in ev}
    bi = GRID.index(BASE_W)
    base_reps = {k: [g[bi] if g else None for g in reps_grid[k]] for k in ev}
    pc0 = {k: pcond(s0[k], base_reps[k]) for k in ev}
    p0 = {k: pc0[k][0] for k in ev}
    withp = [k for k in ev if p0[k] is not None]
    val = [k for k in withp if p0[k] < ALPHA]
    rk0 = ranking(ev, s0, p0)
    print(f"[base v2] p calculable {len(withp)} · mezclas insuficientes {len(ev) - len(withp)} · "
          f"p<0,05 {len(val)} · top 6 {[kh[k] for k in rk0[:6]]}")
    if sorted(kh[k] for k in val) != sorted(VALIDATED):
        print(f"  AVISO: validados distintos de v2: {[kh[k] for k in val]}")
    print(f"  ({time.time() - t0:.0f} s)")

    # ---- (b) rejilla ----
    in5 = {k: 0 for k in V}
    in10 = {k: 0 for k in V}
    for gi, w in enumerate(GRID):
        sc = {k: real_grid[k][gi] for k in ev}
        pv = {k: pcond(sc[k], [g[gi] if g else None for g in reps_grid[k]])[0] for k in ev}
        rk = ranking(ev, sc, pv)
        for k in V:
            in5[k] += k in rk[:5]
            in10[k] += k in rk[:10]
        print(f"  [b] {w}: p<0,05 {sum(1 for k in ev if pv[k] is not None and pv[k] < ALPHA):2d} "
              f"top5 {[kh[k] for k in rk[:5]]}")
    # comprobación del monkeypatch: los pesos cambiados por signature dan lo mismo que la rejilla
    chk_w = GRID[0]
    old = set_weights(chk_w)
    bad = sum(abs(score(records[k]["cords"]) - real_grid[k][0]) > 1e-9 for k in V)
    set_weights(old)
    print(f"  [b] verificación monkeypatch de pesos {chk_w}: {bad} discrepancias")

    # ---- (d) z ----
    z = {}
    for k in withp:
        rs = [s for s in base_reps[k] if s is not None]
        sd = statistics.pstdev(rs)
        z[k] = (s0[k] - statistics.mean(rs)) / sd if sd > 0 else float("-inf")
    zr = sorted(withp, key=lambda k: -z[k])
    zv = sorted(V, key=lambda k: -z[k])
    print("  [d] top 10 por z: " + ", ".join(f"{kh[k]} {z[k]:.2f}" for k in zr[:10]))

    # ---- (e) semillas 7 y 2026 (solo los 13) ----
    pe = {SEEDS[0]: {k: p0[k] for k in V}}
    ne = {SEEDS[0]: {k: pc0[k][1] for k in V}}
    for sd in SEEDS[1:]:
        rp = null.replicate_scores({k: records[k] for k in V}, score, args.reps, seed=sd)
        pe[sd], ne[sd] = {}, {}
        for k in V:
            pe[sd][k], ne[sd][k] = pcond(s0[k], rp[k])
    print(f"  [e] listo ({time.time() - t0:.0f} s)")

    # ---- (a) invertido (solo los 13) ----
    rev = {k: list(reversed(records[k]["cords"])) for k in V}
    rreal = {k: score(rev[k]) for k in V}
    rev_ok = [k for k in V if rreal[k] is not None]
    rreps = null.replicate_scores({k: {"cords": rev[k]} for k in rev_ok}, score, args.reps, seed=SEEDS[0])
    pa = {k: (pcond(rreal[k], rreps[k]) if k in rreps else (None, 0)) for k in V}
    print(f"  [a] listo ({time.time() - t0:.0f} s)")

    # ---- (c) nulo por grupos ----
    rng = random.Random(4242)
    pcg, ncg, obsg = {}, {}, {}
    for k in V:
        cords = records[k]["cords"]
        obsg[k] = score(relabel(cords))
        reps = [score(group_shuffle(cords, rng)) for _ in range(args.reps)]
        pcg[k], ncg[k] = pcond(obsg[k], reps)
    print(f"  [c] listo ({time.time() - t0:.0f} s)")

    # ---- (f) 179 permutaciones ----
    hu = dict(signature.M_SUM)
    basev = [hu[r] for r in ROLES]
    perms = sorted(set(itertools.permutations(basev)) - {tuple(basev)})
    pesp, gecount = {}, {}
    nbad = 0
    for k in V:
        wins = precompute(records[k]["cords"])
        h = best_under(wins, hu)
        nbad += abs(h - s0[k]) > 1e-9
        ge = sum(best_under(wins, dict(zip(ROLES, pp))) >= h - 1e-12 for pp in perms)
        gecount[k] = ge
        pesp[k] = (1 + ge) / (1 + len(perms))
    # verificación con set_model_sums sobre 3 permutaciones
    for pp in perms[:3]:
        old = signature.set_model_sums(dict(zip(ROLES, pp)))
        for k in V:
            nbad += abs(score(records[k]["cords"]) - best_under(precompute(records[k]["cords"]),
                                                                 dict(zip(ROLES, pp)))) > 1e-9
        signature.set_model_sums(old)
    print(f"  [f] {len(perms)} permutaciones distintas; verificación {nbad} discrepancias "
          f"({time.time() - t0:.0f} s)")

    # ---- tabla ----
    rows = []
    for k in V:
        flag, ncords, singles = tiny_flag(records[k]["cords"], best[k])
        t = {
            "a": pa[k][0] is not None and pa[k][0] < ALPHA,
            "b": in10[k] / len(GRID) >= 0.75,
            "c": pcg[k] is not None and pcg[k] < ALPHA,
            "d": zr.index(k) < 10,
            "e": all(pe[s][k] is not None and pe[s][k] < ALPHA for s in SEEDS),
            "f": pesp[k] < ALPHA,
        }
        n = sum(t.values())
        verdict = "CONFIRMADO" if n >= 4 else ("DÉBIL" if n >= 2 else "RECHAZADO")
        rows.append(dict(k=k, kh=kh[k], score=s0[k], t=t, n=n, verdict=verdict, flag=flag,
                         ncords=ncords, singles=singles))
    print("\nKH | puntaje | (a) p inv [punt inv] | (b) top5% top10% | (c) p grupos [ev] | "
          "(d) z [puesto global/validados] | (e) p 1549/7/2026 | (f) p_esp [#ge] | (g) | pasa | veredicto")
    for r in rows:
        k = r["k"]
        print(f"{r['kh']} | {r['score']:.4f} | {fmt(pa[k][0])} [{fmt(rreal[k])}] | "
              f"{100 * in5[k] / len(GRID):.0f}% {100 * in10[k] / len(GRID):.0f}% | {fmt(pcg[k])} [{ncg[k]}] | "
              f"{z[k]:.2f} [{zr.index(k) + 1}/{zv.index(k) + 1}] | "
              + "/".join(fmt(pe[s][k]) for s in SEEDS)
              + f" [ev {'/'.join(str(ne[s][k]) for s in SEEDS)}] | {pesp[k]:.4f} [{gecount[k]}] | "
              f"{'SÍ' if r['flag'] else 'no'} ({r['ncords']} col., {r['singles']} grupos de 1) | "
              f"{r['n']}/6 {''.join(x if ok else '-' for x, ok in r['t'].items())} | {r['verdict']}")

    robust = sorted(rows, key=lambda r: (-r["n"], pesp[r["k"]], -r["score"]))
    print("\n[ranking por robustez] (#ataques desc, p_esp asc, puntaje desc)")
    for i, r in enumerate(robust, 1):
        print(f"  {i:2d}. {r['kh']} {r['n']}/6 p_esp {pesp[r['k']]:.4f} puntaje {r['score']:.4f} "
              f"{r['verdict']}{' · DIMINUTO' if r['flag'] else ''}"
              f"{' · ' + COMPOSITE[r['kh']] if r['kh'] in COMPOSITE else ''}")
    rt5 = [r["kh"] for r in robust[:5]]
    print(f"  top 5 robusto {rt5} · 6.º {robust[5]['kh']}")
    print(f"  top 5 v2      {V2_TOP5} · 6.º {V2_SIXTH}")
    print(f"  comunes {sorted(set(rt5) & set(V2_TOP5))} · salen {sorted(set(V2_TOP5) - set(rt5))} · "
          f"entran {sorted(set(rt5) - set(V2_TOP5))}")

    # ---- markdown ----
    L = ["# Ranking por robustez · Escéptico iter 3", "",
         f"Script: `explore/esceptico_iter3.py` ({args.reps} mezclas por ataque, p condicional con "
         f"mínimo {MIN_EV} mezclas evaluables). Solución probada: v2 (sin no colgantes, sin grupo 0).", "",
         "Ataques: (a) orden invertido p<0,05 · (b) top 10 validado en ≥75 % de 16 pesos · "
         "(c) mezcla por grupos enteros p<0,05 · (d) top 10 por z entre los "
         f"{len(withp)} registros con p · (e) p<0,05 con semillas 1549, 7 y 2026 · "
         "(f) p_esp<0,05 frente a las 179 permutaciones de sumas · (g) bandera de registro diminuto "
         "(<20 colgantes o ≥4 grupos de una cuerda en la ventana; no cuenta).",
         "Veredicto: CONFIRMADO ≥4 de 6, DÉBIL 2–3, RECHAZADO ≤1. Orden: ataques que pasa, p_esp, puntaje.", "",
         "| # | KH | Puntaje | (a) p inv | (b) top5 / top10 | (c) p grupos | (d) z (puesto) | "
         "(e) p 1549 / 7 / 2026 | (f) p_esp | (g) | Pasa | Veredicto |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(robust, 1):
        k = r["k"]
        note = f" ({COMPOSITE[r['kh']]})" if r["kh"] in COMPOSITE else ""
        L.append(f"| {i} | {r['kh']}{note} | {r['score']:.3f} | {fmt(pa[k][0])} | "
                 f"{100 * in5[k] / len(GRID):.0f} % / {100 * in10[k] / len(GRID):.0f} % | {fmt(pcg[k])} | "
                 f"{z[k]:.2f} ({zr.index(k) + 1}) | " + " / ".join(fmt(pe[s][k]) for s in SEEDS)
                 + f" | {pesp[k]:.3f} | {'diminuto' if r['flag'] else '—'} ({r['ncords']} col., "
                 f"{r['singles']} de 1) | {r['n']}/6 {''.join(x if ok else '-' for x, ok in r['t'].items())} | "
                 f"{r['verdict']} |")
    L += ["", f"Top 5 robusto: {', '.join(rt5)}; 6.º {robust[5]['kh']}.",
          f"Top 5 v2 por puntaje: {', '.join(V2_TOP5)}; 6.º {V2_SIXTH}.",
          f"Comunes: {', '.join(sorted(set(rt5) & set(V2_TOP5))) or 'ninguno'}. "
          f"Salen: {', '.join(sorted(set(V2_TOP5) - set(rt5))) or 'ninguno'}. "
          f"Entran: {', '.join(sorted(set(rt5) - set(V2_TOP5))) or 'ninguno'}.", ""]
    out = os.path.join(ROOT, "loop", "robustez_iter3.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"\nescrito {out} · {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
