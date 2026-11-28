"""Escéptico · iteración 1: intenta romper el top 5 de la firma de Huánuco.

Ataques (criterios y nulos declarados antes de correr):
  H03  orden de lectura invertido (cuerdas al revés, los grupos las siguen).
  H16  rejilla de pesos (estructura, patrones, color = resto); p recalculado por pesos
       con mezclas dentro del registro (misma semilla que run.py).
  H17a nulo por GRUPOS: se reordenan los grupos enteros, cada uno con su orden interno.
  H17b nulo entre registros: el puntaje real frente al de los registros de tamaño
       parecido (±25 % de cuerdas de nivel 1).
  H18  tamaño: Spearman entre el mejor puntaje y el número de ventanas evaluadas;
       nuevo orden por z frente a las propias mezclas.
  H19  comparaciones múltiples: p < 0,05 esperados por azar vs observados, y cuántos
       p < 0,05 dan modelos de control (sumas permutadas) con el mismo método.

Uso: python3 explore/esceptico_iter1.py --data <corpus open-quipu/quipus> [--reps 200]
Solo librería estándar. No modifica quipu/ ni results/.
"""
import argparse
import itertools
import math
import os
import random
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from quipu import load, null, signature  # noqa: E402

TOP5 = ["KH0008", "KH0359", "KH0007", "KH0358", "KH0123"]
WS = [0.4, 0.5, 0.6, 0.7]
WP = [0.1, 0.2, 0.25, 0.3]
GRID = [(s, p, round(1 - s - p, 4)) for s in WS for p in WP if 1 - s - p >= 0]
BASE_W = (0.5, 0.25, 0.25)


def window_components(cords):
    """Lista de (estructura, patrones, color) de cada ventana completa."""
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


def score(cords):
    return (signature.best_match(cords)[0] or {}).get("score")


def relabel(cords):
    """Cada corrida contigua de grupo recibe un id propio (para poder mover bloques)."""
    out, gid, prev = [], -1, object()
    for c in cords:
        if c["group"] != prev:
            gid += 1
            prev = c["group"]
        d = dict(c)
        d["group"] = gid
        out.append(d)
    return out


def group_shuffle(cords, rng):
    cords = relabel(cords)
    blocks = []
    for c in cords:
        if blocks and blocks[-1][0]["group"] == c["group"]:
            blocks[-1].append(c)
        else:
            blocks.append([c])
    rng.shuffle(blocks)
    return [c for b in blocks for c in b]


def pval(obs, reps):
    return (1 + sum(1 for s in reps if s is not None and s >= obs)) / (1 + len(reps))


def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = rank(x), rank(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den


def binom_sf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--reps-control", type=int, default=100)
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    kh = {k: r["kh"] for k, r in records.items()}
    real = {k: signature.best_match(r["cords"]) for k, r in records.items()}
    evaluable = [k for k in records if real[k][0]]
    score0 = {k: real[k][0]["score"] for k in evaluable}
    nwin = {k: real[k][1] for k in evaluable}
    by_kh = {kh[k]: k for k in evaluable}
    print(f"registros {len(records)}, evaluables {len(evaluable)}")

    # ---- Línea base + rejilla de pesos (una pasada, misma semilla y orden que run.py) ----
    sub = {k: records[k] for k in evaluable}
    reps_grid = null.replicate_scores(sub, grid_best, args.reps, seed=1549)
    real_grid = {k: grid_best(records[k]["cords"]) for k in evaluable}
    bi = GRID.index(BASE_W)
    p0 = {k: pval(score0[k], [g[bi] if g else None for g in reps_grid[k]]) for k in evaluable}
    def ranking(sc, pv):
        raw = sorted(evaluable, key=lambda k: (-sc[k], pv[k]))
        return [k for k in raw if pv[k] < 0.05] + [k for k in raw if pv[k] >= 0.05]
    base_rank = ranking(score0, p0)
    base_top = [kh[k] for k in base_rank[:6]]
    print(f"\n[base] p<0,05: {sum(p0[k] < 0.05 for k in evaluable)} · top6 {base_top}")
    assert base_top[:5] == TOP5, "la línea base no reproduce el top 5"
    for x in TOP5 + [base_top[5]]:
        k = by_kh[x]
        print(f"  {x} score {score0[k]:.4f} p {p0[k]:.3f} ventanas {nwin[k]} cuerdas {len(records[k]['cords'])}")

    # ---- H16 ----
    print("\n[H16] rejilla de pesos (estructura, patrones, color), p recalculado con "
          f"{args.reps} mezclas por pesos")
    stay = {x: 0 for x in TOP5}
    entrants = {}
    for gi, w in enumerate(GRID):
        sc = {k: real_grid[k][gi] for k in evaluable}
        pv = {k: pval(sc[k], [g[gi] if g else None for g in reps_grid[k]]) for k in evaluable}
        top = [kh[k] for k in ranking(sc, pv)[:5]]
        for x in TOP5:
            stay[x] += x in top
        for x in top:
            if x not in TOP5:
                entrants[x] = entrants.get(x, 0) + 1
        print(f"  {w}: n p<0,05={sum(pv[k] < 0.05 for k in evaluable):2d} top5={top}")
    print("  estabilidad en top 5 (" + str(len(GRID)) + " pesos): " +
          ", ".join(f"{x} {100 * stay[x] / len(GRID):.0f}%" for x in TOP5))
    print("  entran: " + ", ".join(f"{x} {100 * n / len(GRID):.0f}%" for x, n in
                                   sorted(entrants.items(), key=lambda t: -t[1])))

    # ---- H03 orden invertido ----
    print(f"\n[H03] orden invertido ({args.reps} mezclas dentro del registro invertido)")
    rev = {k: list(reversed(records[k]["cords"])) for k in records}
    rreal = {k: score(rev[k]) for k in records}
    rev_eval = [k for k in records if rreal[k] is not None]
    rreps = null.replicate_scores({k: {"cords": rev[k]} for k in rev_eval}, score, args.reps, seed=1549)
    rp = {k: pval(rreal[k], rreps[k]) for k in rev_eval}
    rraw = sorted(rev_eval, key=lambda k: (-rreal[k], rp[k]))
    rrank = [k for k in rraw if rp[k] < 0.05] + [k for k in rraw if rp[k] >= 0.05]
    print(f"  evaluables al revés {len(rev_eval)}; p<0,05: {sum(rp[k] < 0.05 for k in rev_eval)}")
    print(f"  top 6 al revés: {[kh[k] for k in rrank[:6]]}")
    for x in TOP5:
        k = by_kh[x]
        pos = rrank.index(k) + 1 if k in rrank else None
        print(f"  {x}: directo {score0[k]:.4f} (p {p0[k]:.3f}) · invertido "
              f"{rreal[k] if rreal[k] is None else round(rreal[k], 4)} (p {rp.get(k)}) puesto {pos}")
    better = [(kh[k], round(rreal[k], 4), round(score0.get(k, 0), 4), round(rp[k], 3))
              for k in rev_eval if rp[k] < 0.05 and (k not in score0 or rreal[k] > score0[k])]
    better.sort(key=lambda t: -t[1])
    print(f"  validados al revés con puntaje mayor que al derecho: {len(better)}; primeros: {better[:6]}")

    # ---- H17a nulo por grupos (top 10) ----
    top10 = base_rank[:10]
    print(f"\n[H17a] nulo por grupos enteros ({args.reps} réplicas, top 10)")
    rng = random.Random(4242)
    p_grp = {}
    for k in top10:
        cords = records[k]["cords"]
        obs = score(relabel(cords))
        reps = [score(group_shuffle(cords, rng)) for _ in range(args.reps)]
        p_grp[k] = pval(obs, reps)
        ok = sum(s is not None for s in reps)
        print(f"  {kh[k]}: obs {obs:.4f} p_grupos {p_grp[k]:.3f} (réplicas evaluables {ok}/{args.reps}, "
              f"media {statistics.mean([s for s in reps if s is not None]):.4f})")

    # ---- H17b nulo entre registros ----
    print("\n[H17b] nulo entre registros de tamaño parecido (±25 % de cuerdas)")
    p_x = {}
    for k in top10:
        n = len(records[k]["cords"])
        donors = [d for d in records if d != k and 0.75 * n <= len(records[d]["cords"]) <= 1.25 * n]
        ev = [d for d in donors if real[d][0]]
        ge = sum(real[d][0]["score"] >= score0[k] for d in ev)
        p_x[k] = (1 + ge) / (1 + len(ev))
        print(f"  {kh[k]} ({n} cuerdas): donantes {len(donors)}, evaluables {len(ev)}, "
              f">= real {ge}, p_entre {p_x[k]:.3f}")

    # ---- H18 tamaño ----
    print("\n[H18] tamaño")
    ks = evaluable
    rho = spearman([score0[k] for k in ks], [nwin[k] for k in ks])
    rho_n = spearman([score0[k] for k in ks], [len(records[k]["cords"]) for k in ks])
    print(f"  Spearman(puntaje, ventanas evaluadas) = {rho:.3f}; con cuerdas = {rho_n:.3f} (n={len(ks)})")
    z = {}
    for k in ks:
        rs = [g[bi] for g in reps_grid[k] if g]
        sd = statistics.pstdev(rs) if len(rs) > 1 else 0
        z[k] = (score0[k] - statistics.mean(rs)) / sd if sd > 0 else float("-inf")  # sin varianza: no se ordena arriba
    zk = [k for k in ks if z[k] != float("-inf")]
    print(f"  registros sin varianza en sus mezclas (z indefinido): {len(ks) - len(zk)}")
    rho_z = spearman([z[k] for k in zk], [nwin[k] for k in zk])
    print(f"  Spearman(z, ventanas) = {rho_z:.3f}")
    zr = sorted(ks, key=lambda k: -z[k])
    print("  top 8 por z: " + ", ".join(f"{kh[k]} z={z[k]:.2f}" for k in zr[:8]))
    for x in TOP5:
        k = by_kh[x]
        print(f"  {x}: z {z[k]:.2f}, puesto por z {zr.index(k) + 1}")

    # ---- H19 comparaciones múltiples ----
    print("\n[H19] comparaciones múltiples")
    obs05 = sum(p0[k] < 0.05 for k in ks)
    n = len(ks)
    print(f"  esperados por azar {n * 0.05:.1f} de {n}; observados {obs05}; "
          f"P(Binom(n,0,05) >= obs) = {binom_sf(obs05, n, 0.05):.2e}")
    bonf = sum(p0[k] < 0.05 / n for k in ks)
    print(f"  Bonferroni (p < {0.05 / n:.5f}): {bonf} (mínimo p alcanzable con {args.reps} mezclas = "
          f"{1 / (args.reps + 1):.4f})")
    base_sums = dict(signature.M_SUM)
    vals = [base_sums[r] for r in signature.ROLES]
    perms = [pp for pp in itertools.permutations(vals) if list(pp) != vals]
    random.Random(7).shuffle(perms)
    seen, ctrl = set(), []
    for pp in perms:
        if tuple(pp) in seen:
            continue
        seen.add(tuple(pp))
        if len(seen) > 3:
            break
        signature.set_model_sums({r: v for r, v in zip(signature.ROLES, pp)})
        rs = {k: score(records[k]["cords"]) for k in evaluable}
        ek = [k for k in evaluable if rs[k] is not None]
        rp_c = null.replicate_scores({k: records[k] for k in ek}, score, args.reps_control, seed=len(seen))
        n05 = sum(pval(rs[k], rp_c[k]) < 0.05 for k in ek)
        top5c = sum(pval(rs[by_kh[x]], rp_c[by_kh[x]]) < 0.05 for x in TOP5 if by_kh[x] in ek)
        ctrl.append(n05)
        print(f"  control sumas {list(pp)}: p<0,05 en {n05} de {len(ek)} ({args.reps_control} mezclas); "
              f"top5 de Huánuco con p<0,05 bajo este control: {top5c}/5")
    signature.set_model_sums(base_sums)

    # ---- Veredicto ----
    print("\n[veredicto] ataques superados (de 5): estabilidad pesos >= 75 %, invertido p<0,05, "
          "p_grupos<0,05, p_entre<0,05, z en top 10")
    for x in TOP5:
        k = by_kh[x]
        tests = {
            "pesos": stay[x] / len(GRID) >= 0.75,
            "invertido": rp.get(k, 1) < 0.05,
            "grupos": p_grp.get(k, 1) < 0.05,
            "entre": p_x.get(k, 1) < 0.05,
            "z": zr.index(k) < 10,
        }
        nok = sum(tests.values())
        v = "CONFIRMADO" if nok >= 3 else ("DÉBIL" if nok >= 2 else "RECHAZADO")
        print(f"  {x}: {nok}/5 {tests} -> {v}")
    print(f"\n{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
