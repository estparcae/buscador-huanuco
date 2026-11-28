"""Escéptico · iteración 2: ataques sobre la versión SIN cuerdas no colgantes (F2) y H24.

Versión probada: se excluyen del nivel 1 las cuerdas con okr_classification
T, TPA, M, K, PA, X, A, B, C, D, E, F (igual que explore/h02_sin_no_colgantes.py).
La guía oficial dice que las cuerdas T salen hacia arriba: no son colgantes.

Tarea 1 · ataques (criterios declarados antes de correr, iguales a la iter 1 salvo (b) y (e)):
  (a) orden invertido: p < 0,05 con 200 mezclas dentro del registro invertido (semilla 1549).
  (b) rejilla de 16 pesos (estructura x patrones, color = resto), p recalculado por pesos;
      pasa si sigue en el top 10 validado en >= 75 % de los pesos (se informa también el top 5).
  (c) nulo por grupos enteros (200 réplicas, semilla 4242): pasa si p_grupos < 0,05.
  (d) z frente a sus propias mezclas (control de tamaño): pasa si queda en el top 10 por z.
  (e) ruido de semilla: p dentro del registro con semillas 1549, 7 y 2026 (200 mezclas c/u);
      pasa si p < 0,05 con las tres.
  Veredicto por candidato: CONFIRMADO >= 3/5, DÉBIL 2/5, RECHAZADO <= 1/5.
  Informativo: nulo entre registros de tamaño parecido (±25 % de cuerdas).

Tarea 2 · H24 sentido de lectura, opción 2 (máximo de los dos sentidos con nulo justo):
  puntaje_max = max(puntaje(directo), puntaje(invertido)); en cada mezcla (dentro del
  registro, en el sentido registrado) se toma también el máximo de leerla en los dos
  sentidos. p_max = (1 + #mezclas con max >= real) / (1 + 200). Semilla 1549.
  Se corre en todos los registros evaluables en algún sentido y se compara el top 10.

Hallazgo de este Escéptico (f): la mezcla oficial cuenta una mezcla no evaluable (un vacío cae
en un grupo de suma) como «no alcanza el puntaje». Se informa además un p condicional, solo
entre mezclas evaluables (mínimo 20), y un veredicto estricto con él.

Uso: python3 explore/esceptico_iter2.py --data <corpus open-quipu/quipus> [--reps 200]
Solo librería estándar. No modifica quipu/ ni results/.
"""
import argparse
import os
import random
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from quipu import load, null, signature  # noqa: E402
from esceptico_iter1 import (GRID, BASE_W, grid_best, group_shuffle, pval,  # noqa: E402
                             relabel, score, spearman)

EXCL = {"T", "TPA", "M", "K", "PA", "X", "A", "B", "C", "D", "E", "F"}
TOP10_F2 = ["KH0008", "KH0123", "KH0243", "KH0536", "KH0480",
            "KH0275", "KH0168", "KH0466", "KH0321", "KH0408"]
SEEDS = (1549, 7, 2026)


MIN_EV = 20  # mínimo de mezclas evaluables para que un p condicional cuente


def pcond(obs, reps):
    """p solo entre las mezclas evaluables (las no evaluables no cuentan a favor ni en contra).
    Devuelve (p, n evaluables); p = None si hay menos de MIN_EV."""
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs for s in v)) / (1 + len(v)), len(v)


def ranking(keys, sc, pv):
    raw = sorted(keys, key=lambda k: (-sc[k], pv[k]))
    return [k for k in raw if pv[k] < 0.05] + [k for k in raw if pv[k] >= 0.05]


def score_max(cords):
    a = score(cords)
    b = score(list(reversed(cords)))
    xs = [s for s in (a, b) if s is not None]
    return max(xs) if xs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=200)
    args = ap.parse_args()
    t0 = time.time()
    base, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    records = {}
    for k, r in base.items():
        cs = [c for c in r["cords"] if c["classification"] not in EXCL]
        if cs:
            records[k] = dict(r, cords=cs)
    kh = {k: r["kh"] for k, r in records.items()}
    real = {k: signature.best_match(r["cords"]) for k, r in records.items()}
    ev = [k for k in records if real[k][0]]
    s0 = {k: real[k][0]["score"] for k in ev}
    nwin = {k: real[k][1] for k in ev}
    by_kh = {kh[k]: k for k in ev}
    print(f"registros con cuerdas tras el filtro {len(records)} (de {len(base)}); evaluables {len(ev)}; "
          f"no evaluados {len(records) - len(ev)}")

    # ---- semilla 1549 + rejilla de pesos (una pasada, mismo orden que h02) ----
    sub = {k: records[k] for k in ev}
    reps_grid = null.replicate_scores(sub, grid_best, args.reps, seed=SEEDS[0])
    real_grid = {k: grid_best(records[k]["cords"]) for k in ev}
    bi = GRID.index(BASE_W)
    pseed = {SEEDS[0]: {k: pval(s0[k], [g[bi] if g else None for g in reps_grid[k]]) for k in ev}}
    p0 = pseed[SEEDS[0]]
    rank0 = ranking(ev, s0, p0)
    top10 = [kh[k] for k in rank0[:10]]
    print(f"\n[base sin no colgantes] p<0,05: {sum(p0[k] < 0.05 for k in ev)} · top 10 {top10}")
    if top10 != TOP10_F2:
        print("  AVISO: el top 10 no coincide con el de F2")
    T10 = [by_kh[x] for x in TOP10_F2]

    # ---- (e) semillas ----
    print(f"\n[e] ruido de semilla ({args.reps} mezclas por semilla)")
    rseed = {SEEDS[0]: {k: [g[bi] if g else None for g in reps_grid[k]] for k in ev}}
    for sd in SEEDS[1:]:
        rp = null.replicate_scores(sub, score, args.reps, seed=sd)
        rseed[sd] = rp
        pseed[sd] = {k: pval(s0[k], rp[k]) for k in ev}
    for sd in SEEDS:
        rk = ranking(ev, s0, pseed[sd])
        print(f"  semilla {sd}: p<0,05 en {sum(pseed[sd][k] < 0.05 for k in ev)} · top 10 "
              f"{[kh[k] for k in rk[:10]]}")
    border = [k for k in ev if min(pseed[s][k] for s in SEEDS) < 0.05 <= max(pseed[s][k] for s in SEEDS)]
    print(f"  registros que cruzan 0,05 según la semilla: {len(border)} {[kh[k] for k in border]}")
    for k in T10:
        print(f"  {kh[k]}: puntaje {s0[k]:.4f} p = " + ", ".join(f"{pseed[s][k]:.3f}" for s in SEEDS))

    # ---- (f) mezclas no evaluables ----
    print(f"\n[f] mezclas dentro del registro que no son evaluables (un vacío cae en un grupo de suma)")
    print("    p oficial: una mezcla no evaluable cuenta como «no alcanza»; p condicional: solo mezclas "
          f"evaluables (mínimo {MIN_EV})")
    pc = {s: {k: pcond(s0[k], rseed[s][k]) for k in ev} for s in SEEDS}
    v05 = [k for k in ev if p0[k] < 0.05]
    few = [k for k in v05 if pc[SEEDS[0]][k][1] < 100]
    print(f"  validados (p<0,05) con menos de 100 de {args.reps} mezclas evaluables: {len(few)} de {len(v05)}")
    for sd in SEEDS:
        n = sum(1 for k in ev if pc[sd][k][0] is not None and pc[sd][k][0] < 0.05)
        ne = sum(1 for k in ev if pc[sd][k][0] is None)
        print(f"  semilla {sd}: p condicional < 0,05 en {n} de {len(ev)} (sin mezclas suficientes: {ne})")
    for k in T10:
        print(f"  {kh[k]}: mezclas evaluables {pc[SEEDS[0]][k][1]}/{args.reps} · p condicional = "
              + ", ".join("—" if pc[s][k][0] is None else f"{pc[s][k][0]:.3f}" for s in SEEDS))

    # ---- (b) pesos ----
    print(f"\n[b] rejilla de {len(GRID)} pesos (estructura, patrones, color)")
    in5 = {k: 0 for k in T10}
    in10 = {k: 0 for k in T10}
    for gi, w in enumerate(GRID):
        sc = {k: real_grid[k][gi] for k in ev}
        pv = {k: pval(sc[k], [g[gi] if g else None for g in reps_grid[k]]) for k in ev}
        rk = ranking(ev, sc, pv)
        for k in T10:
            in5[k] += k in rk[:5]
            in10[k] += k in rk[:10]
        print(f"  {w}: p<0,05={sum(pv[k] < 0.05 for k in ev):2d} top5={[kh[k] for k in rk[:5]]}")
    for k in T10:
        print(f"  {kh[k]}: en top 5 {100 * in5[k] / len(GRID):.0f} % · en top 10 {100 * in10[k] / len(GRID):.0f} %")

    # ---- (a) invertido ----
    print(f"\n[a] orden invertido ({args.reps} mezclas, semilla 1549)")
    rev = {k: list(reversed(records[k]["cords"])) for k in records}
    rreal = {k: score(rev[k]) for k in records}
    rev_ev = [k for k in records if rreal[k] is not None]
    rreps = null.replicate_scores({k: {"cords": rev[k]} for k in rev_ev}, score, args.reps, seed=SEEDS[0])
    rp = {k: pval(rreal[k], rreps[k]) for k in rev_ev}
    rrank = ranking(rev_ev, rreal, rp)
    print(f"  evaluables al revés {len(rev_ev)}; p<0,05: {sum(rp[k] < 0.05 for k in rev_ev)}; "
          f"top 10 al revés {[kh[k] for k in rrank[:10]]}")
    for k in T10:
        pos = rrank.index(k) + 1 if k in rrank else None
        rv = rreal.get(k)
        print(f"  {kh[k]}: directo {s0[k]:.4f} · invertido {('—' if rv is None else f'{rv:.4f}')} "
              f"p {rp.get(k, '—') if k not in rp else round(rp[k], 3)} puesto {pos}")

    # ---- (c) nulo por grupos ----
    print(f"\n[c] nulo por grupos enteros ({args.reps} réplicas, semilla 4242)")
    rng = random.Random(4242)
    pgrp, pgc = {}, {}
    for k in T10:
        cords = records[k]["cords"]
        obs = score(relabel(cords))
        reps = [score(group_shuffle(cords, rng)) for _ in range(args.reps)]
        okr = [s for s in reps if s is not None]
        pgrp[k] = pval(obs, reps)
        pgc[k] = pcond(obs, reps)[0]
        print(f"  {kh[k]}: obs {obs:.4f} p_grupos {pgrp[k]:.3f} · condicional "
              f"{'—' if pgc[k] is None else round(pgc[k], 3)} (evaluables {len(okr)}/{args.reps}, "
              f"media {statistics.mean(okr) if okr else float('nan'):.4f})")

    # ---- (d) z por tamaño ----
    print("\n[d] tamaño y z frente a sus mezclas (semilla 1549)")
    rho = spearman([s0[k] for k in ev], [nwin[k] for k in ev])
    z = {}
    for k in ev:
        rs = [g[bi] for g in reps_grid[k] if g]
        sd = statistics.pstdev(rs) if len(rs) > 1 else 0
        z[k] = (s0[k] - statistics.mean(rs)) / sd if sd > 0 else float("-inf")
    zk = [k for k in ev if z[k] != float("-inf")]
    zr = sorted(ev, key=lambda k: -z[k])
    print(f"  Spearman(puntaje, ventanas) {rho:.3f}; Spearman(z, ventanas) "
          f"{spearman([z[k] for k in zk], [nwin[k] for k in zk]):.3f}; sin varianza {len(ev) - len(zk)}")
    print("  top 10 por z: " + ", ".join(f"{kh[k]} {z[k]:.2f}" for k in zr[:10]))
    for k in T10:
        print(f"  {kh[k]}: z {z[k]:.2f} puesto {zr.index(k) + 1} · ventanas {nwin[k]}")

    # ---- informativo: entre registros ----
    print("\n[info] nulo entre registros de tamaño parecido (±25 % cuerdas)")
    for k in T10:
        n = len(records[k]["cords"])
        donors = [d for d in ev if d != k and 0.75 * n <= len(records[d]["cords"]) <= 1.25 * n]
        ge = sum(s0[d] >= s0[k] for d in donors)
        print(f"  {kh[k]}: donantes evaluables {len(donors)}, >= real {ge}, p_entre {(1 + ge) / (1 + len(donors)):.3f}")

    # ---- veredicto ----
    print("\n[veredicto] (a) invertido p<0,05 · (b) top 10 en >=75 % de pesos · (c) p_grupos<0,05 · "
          "(d) top 10 por z · (e) p<0,05 con las 3 semillas")
    for k in T10:
        t = {"a": rp.get(k, 1) < 0.05, "b": in10[k] / len(GRID) >= 0.75, "c": pgrp[k] < 0.05,
             "d": zr.index(k) < 10, "e": all(pseed[s][k] < 0.05 for s in SEEDS)}
        n = sum(t.values())
        v = "CONFIRMADO" if n >= 3 else ("DÉBIL" if n == 2 else "RECHAZADO")
        print(f"  {kh[k]}: {n}/5 {''.join(x if ok else '-' for x, ok in t.items())} -> {v}")

    print("\n[veredicto estricto] igual, pero (c) y (e) con p condicional (sin mezclas suficientes = no pasa)")
    for k in T10:
        t = {"a": rp.get(k, 1) < 0.05, "b": in10[k] / len(GRID) >= 0.75,
             "c": pgc[k] is not None and pgc[k] < 0.05, "d": zr.index(k) < 10,
             "e": all(pc[s][k][0] is not None and pc[s][k][0] < 0.05 for s in SEEDS)}
        n = sum(t.values())
        v = "CONFIRMADO" if n >= 3 else ("DÉBIL" if n == 2 else "RECHAZADO")
        print(f"  {kh[k]}: {n}/5 {''.join(x if ok else '-' for x, ok in t.items())} -> {v}")

    # ---- Tarea 2 · H24 opción 2 ----
    print(f"\n[H24] máximo de los dos sentidos con nulo justo ({args.reps} mezclas, semilla 1549)")
    mreal = {k: score_max(records[k]["cords"]) for k in records}
    mev = [k for k in records if mreal[k] is not None]
    mreps = null.replicate_scores({k: records[k] for k in mev}, score_max, args.reps, seed=SEEDS[0])
    pm = {k: pval(mreal[k], mreps[k]) for k in mev}
    mrank = ranking(mev, mreal, pm)
    print(f"  evaluables en algún sentido {len(mev)}; p_max<0,05: {sum(pm[k] < 0.05 for k in mev)} "
          f"(opción 1, solo directo: {sum(p0[k] < 0.05 for k in ev)} de {len(ev)})")
    print(f"  top 10 opción 2: {[kh[k] for k in mrank[:10]]}")
    print(f"  top 10 opción 1: {TOP10_F2}")
    for k in T10:
        d = "directo" if mreal[k] == s0[k] else "invertido"
        pmc = pcond(mreal[k], mreps[k])[0]
        print(f"  {kh[k]}: max {mreal[k]:.4f} ({d}) p_max {pm[k]:.3f} · cond "
              f"{'—' if pmc is None else round(pmc, 3)} (p directo {p0[k]:.3f}) "
              f"puesto opción 2 {mrank.index(k) + 1}")
    new = [k for k in mrank[:10] if k not in T10]
    for k in new:
        d = "invertido" if (k not in s0 or mreal[k] > s0[k]) else "directo"
        print(f"  entra {kh[k]}: max {mreal[k]:.4f} ({d}) p_max {pm[k]:.3f} · p directo "
              f"{p0.get(k, '—') if k not in p0 else round(p0[k], 3)} · p invertido "
              f"{round(rp[k], 3) if k in rp else '—'}")
    print(f"\n{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
