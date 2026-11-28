"""H01 · Duplicados y quipus hermanos.

Criterio (declarado antes de mirar):
  duplicado  >= 80 % de los valores no nulos de nivel 1 del registro más corto coinciden
             en posición con el otro, con el mejor desfase y en cualquiera de los dos
             sentidos (directo o invertido); o mismo museo + mismo número de museo.
  hermanos   mismo museo + misma procedencia y una corrida idéntica de >= 10 valores de
             nivel 1 consecutivos (posición a posición, sin vacíos: un vacío corta la corrida).
  Se evalúa la coincidencia de valores solo si el registro más corto tiene >= 10 valores
  no nulos. Un vacío no es cero: nunca coincide con nada.
Nulo: pares al azar de registros de tamaño parecido (cuerdas de nivel 1 dentro de +-20 %),
  de quipus distintos; qué tan seguido aparecen esos solapes por azar. Para cada par marcado
  además: 1000 mezclas dentro del registro (se barajan los valores de uno de los dos).

Uso: python3 explore/h01_duplicados.py --data <open-quipu/quipus>
"""
import argparse
import csv
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from quipu import load  # noqa: E402

SEED = 1549
MIN_VALS = 10
DUP_FRAC = 0.80
RUN_K = 10


def overlap(a, b):
    """Mejor fracción de coincidencias posicionales (desfase libre) sobre min(no nulos)."""
    na = sum(v is not None for v in a)
    nb = sum(v is not None for v in b)
    m = min(na, nb)
    if m < MIN_VALS:
        return None, 0, None
    pos = defaultdict(list)
    for j, v in enumerate(b):
        if v is not None:
            pos[v].append(j)
    votes = Counter()
    for i, v in enumerate(a):
        if v is not None:
            for j in pos.get(v, ()):
                votes[j - i] += 1
    if not votes:
        return 0.0, 0, 0
    d, c = votes.most_common(1)[0]
    return c / m, c, d


def longest_run(a, b):
    """Corrida más larga de valores no nulos idénticos a desfase fijo. Devuelve (largo, i, j)."""
    best = (0, -1, -1)
    n, m = len(a), len(b)
    for d in range(-(n - 1), m):
        run = 0
        i0 = max(0, -d)
        for i in range(i0, n):
            j = i + d
            if j >= m:
                break
            if a[i] is not None and a[i] == b[j]:
                run += 1
                if run > best[0]:
                    best = (run, i - run + 1, j - run + 1)
            else:
                run = 0
    return best


def both(a, b):
    o1 = overlap(a, b)
    o2 = overlap(a, b[::-1])
    r1 = longest_run(a, b)
    r2 = longest_run(a, b[::-1])
    ov = max([o for o in (o1, o2) if o[0] is not None], key=lambda o: o[0], default=(None, 0, None))
    rev_ov = o2[0] is not None and (o1[0] is None or o2[0] > o1[0])
    run = max(r1, r2)
    return ov, rev_ov, run, (r2[0] > r1[0])


def kgrams(vals, k):
    out = set()
    run = 0
    for i, v in enumerate(vals):
        run = run + 1 if v is not None else 0
        if run >= k:
            out.add(tuple(vals[i - k + 1:i + 1]))
    return out


def norm_museum(s):
    s = (s or "").lower()
    for a, b in (("goteborg", "gothenburg"), ("världskulturmuseet", "museum for world culture"),
                 ("museum für völkerkunde", "ethnologisches museum")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def norm_num(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def museum_numbers(data):
    out = {}
    for f in ("okr_khipu_main.csv", "as1_as9_khipu_main.csv"):
        p = os.path.join(data, "large/csv", f)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8-sig") as fh:
            for x in csv.DictReader(fh):
                q = x.get("quipu_id")
                if q and x.get("MUSEUM_NUM"):
                    out.setdefault(q, x["MUSEUM_NUM"].strip())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--null-pairs", type=int, default=3000)
    ap.add_argument("--shuffles", type=int, default=1000)
    args = ap.parse_args()
    rnd = random.Random(SEED)

    records, nq = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    mnum = museum_numbers(args.data)
    keys = sorted(records)
    V = {k: [c["value"] for c in records[k]["cords"]] for k in keys}
    nn = {k: sum(v is not None for v in V[k]) for k in keys}
    meta = {k: records[k] for k in keys}
    print(f"registros: {len(keys)} (quipus {nq})")

    # ranking
    rank = {}
    rp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results/ranking.csv")
    with open(rp, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["puesto"]:
                rank[row["registro"]] = int(row["puesto"])

    evaluable = [k for k in keys if nn[k] >= MIN_VALS]
    noeval = [k for k in keys if nn[k] < MIN_VALS]
    mostly_null = [k for k in keys if len(V[k]) and nn[k] / len(V[k]) < 0.5]
    print(f"evaluables para valores (>= {MIN_VALS} no nulos): {len(evaluable)}; no evaluables: {len(noeval)}")
    print(f"registros con > 50 % de vacíos en nivel 1: {len(mostly_null)}")
    sin_num = [k for k in keys if meta[k]["quipu_id"] not in mnum]
    print(f"registros sin número de museo en el corpus: {len(sin_num)}")

    # --- 1. mismo museo + mismo número
    by_num = defaultdict(list)
    by_lot = defaultdict(list)
    for k in keys:
        q = meta[k]["quipu_id"]
        if q in mnum:
            mu = norm_museum(meta[k]["museum"])
            by_num[(mu, norm_num(mnum[q]))].append(k)
            lot = re.sub(r"[\s.\-/]*[a-z]$", "", mnum[q].strip().lower())
            by_lot[(mu, norm_num(lot))].append(k)
    same_num = [g for g in by_num.values() if len({meta[k]["quipu_id"] for k in g}) > 1]
    print(f"\n[1] pares mismo museo + mismo número: {sum(len(g)*(len(g)-1)//2 for g in same_num)}")
    for g in same_num:
        print("   ", [(meta[k]["kh"], meta[k]["quipu_id"], mnum[meta[k]["quipu_id"]]) for k in g])
    same_lot = [g for g in by_lot.values() if len({meta[k]["quipu_id"] for k in g}) > 1 and g not in same_num]
    print(f"    (aparte, no declarado: mismo lote con sufijo a/b distinto: {len(same_lot)} grupos)")
    for g in same_lot:
        print("     ", [(meta[k]["kh"], mnum[meta[k]["quipu_id"]], rank.get(k)) for k in g])

    # --- 2. candidatos por valores
    # 2a: k-gramas (corridas >= 10) exactos
    gram_idx = defaultdict(set)
    for k in evaluable:
        for g in kgrams(V[k], RUN_K):
            gram_idx[g].add(k)
        for g in kgrams(V[k][::-1], RUN_K):
            gram_idx[g].add(k)
    cand_run = set()
    trivial_grams = 0
    for g, ks in gram_idx.items():
        if len(ks) > 1:
            if len(set(g)) == 1:
                trivial_grams += 1
            for a in ks:
                for b in ks:
                    if a < b and meta[a]["quipu_id"] != meta[b]["quipu_id"]:
                        cand_run.add((a, b))
    # 2b: cota por multiconjunto para >= 80 %
    ctr = {k: Counter(v for v in V[k] if v is not None) for k in evaluable}
    cand_dup = set()
    for i, a in enumerate(evaluable):
        for b in evaluable[i + 1:]:
            if meta[a]["quipu_id"] == meta[b]["quipu_id"]:
                continue
            m = min(nn[a], nn[b])
            ca, cb = ctr[a], ctr[b]
            if len(ca) > len(cb):
                ca, cb = cb, ca
            inter = sum(min(c, cb.get(v, 0)) for v, c in ca.items())
            if inter >= DUP_FRAC * m:
                cand_dup.add((a, b))
    cands = cand_run | cand_dup
    print(f"\n[2] candidatos: corrida>=10 {len(cand_run)}, cota 80 % {len(cand_dup)}; total {len(cands)}")

    flagged = []
    for a, b in sorted(cands):
        ov, rev_ov, run, rev_run = both(V[a], V[b])
        frac = ov[0] or 0
        runvals = V[a][run[1]:run[1] + run[0]] if run[0] else []
        dup = frac >= DUP_FRAC
        same_mp = (norm_museum(meta[a]["museum"]) == norm_museum(meta[b]["museum"])
                   and meta[a]["provenance"] and meta[a]["provenance"] == meta[b]["provenance"])
        same_m = norm_museum(meta[a]["museum"]) == norm_museum(meta[b]["museum"])
        sib = run[0] >= RUN_K and same_mp
        if dup or run[0] >= RUN_K:
            flagged.append(dict(a=a, b=b, frac=frac, n_match=ov[1], rev=rev_ov, run=run[0], rev_run=rev_run,
                                run_distinct=len(set(runvals)), zero_share=(runvals.count(0) / len(runvals)) if runvals else 0,
                                dup=dup, sib=sib, same_m=same_m, same_mp=bool(same_mp)))
    print(f"    pares con solape >= 80 % o corrida >= {RUN_K}: {len(flagged)}")
    print(f"    10-gramas compartidos que son un solo valor repetido: {trivial_grams}")

    def tag(k):
        r = meta[k]
        return f'{r["kh"]}/{r["quipu_id"]}(#{rank.get(k, "-")},{r["provenance"] or "?"})'

    print("\n    par | solape | coinc | corrida(distintos,%ceros) | duplicado | hermanos | mismo museo")
    for f in sorted(flagged, key=lambda f: (-f["frac"], -f["run"])):
        print(f'    {tag(f["a"])} ~ {tag(f["b"])} | {f["frac"]:.2f}{"R" if f["rev"] else ""} | {f["n_match"]} | '
              f'{f["run"]}({f["run_distinct"]},{f["zero_share"]:.0%}){"R" if f["rev_run"] else ""} | '
              f'{"SÍ" if f["dup"] else "no"} | {"SÍ" if f["sib"] else "no"} | {"sí" if f["same_m"] else "no"}')

    # --- 3. nulo: pares de tamaño parecido
    size = {k: len(V[k]) for k in evaluable}
    pairs = []
    tries = 0
    while len(pairs) < args.null_pairs and tries < args.null_pairs * 200:
        tries += 1
        a, b = rnd.sample(evaluable, 2)
        if meta[a]["quipu_id"] == meta[b]["quipu_id"]:
            continue
        if abs(size[a] - size[b]) <= 0.2 * max(size[a], size[b]):
            pairs.append((a, b))
    fr, rn = [], []
    for a, b in pairs:
        ov, _, run, _ = both(V[a], V[b])
        fr.append(ov[0] or 0)
        rn.append(run[0])
    N = len(pairs)
    print(f"\n[3] nulo: {N} pares al azar de tamaño +-20 % (semilla {SEED})")
    print(f"    solape >= 80 %: {sum(x >= DUP_FRAC for x in fr)} ({sum(x >= DUP_FRAC for x in fr)/N:.2%}); "
          f"mediana {sorted(fr)[N//2]:.2f}; p95 {sorted(fr)[int(N*.95)]:.2f}")
    print(f"    corrida >= {RUN_K}: {sum(x >= RUN_K for x in rn)} ({sum(x >= RUN_K for x in rn)/N:.2%}); "
          f"mediana {sorted(rn)[N//2]}; p95 {sorted(rn)[int(N*.95)]}; máx {max(rn)}")
    # real (todo el corpus) vs nulo
    tot_pairs = sum(1 for i, a in enumerate(evaluable) for b in evaluable[i + 1:] if meta[a]["quipu_id"] != meta[b]["quipu_id"])
    print(f"    real: {sum(f['dup'] for f in flagged)} duplicados y {sum(f['run'] >= RUN_K for f in flagged)} pares con corrida >= {RUN_K} "
          f"entre {tot_pairs} pares evaluables ({sum(f['run'] >= RUN_K for f in flagged)/tot_pairs:.3%})")

    # --- 4. top 10 contra todos
    top = sorted([k for k in rank if rank[k] <= 10], key=lambda k: rank[k])
    print("\n[4] top 10: mejor pareja de cada uno en todo el corpus")
    for k in top:
        if k not in records:
            continue
        best = None
        for o in evaluable:
            if o == k or meta[o]["quipu_id"] == meta[k]["quipu_id"]:
                continue
            ov, _, run, _ = both(V[k], V[o])
            key = (run[0], ov[0] or 0)
            if best is None or key > best[0]:
                best = (key, o)
        (r, f), o = best
        print(f"    #{rank[k]} {tag(k)} nn={nn[k]}: mejor {tag(o)} corrida {r}, solape {f:.2f}")

    # par explícito KH0358 ~ KH0359 y prueba de mezcla para pares marcados del top 10
    def kh_key(kh):
        return next(k for k in keys if meta[k]["kh"] == kh)
    focus = [(kh_key("KH0358"), kh_key("KH0359")), (kh_key("KH0007"), kh_key("KH0008"))]
    for f in flagged:
        if (rank.get(f["a"], 99) <= 10 or rank.get(f["b"], 99) <= 10) and (f["a"], f["b"]) not in focus:
            focus.append((f["a"], f["b"]))
    print("\n[5] pares de foco: real vs mezcla dentro del registro (se baraja el segundo)")
    for a, b in focus:
        ov, _, run, _ = both(V[a], V[b])
        f0, r0 = ov[0] or 0, run[0]
        ge_f = ge_r = 0
        bb = V[b][:]
        for _ in range(args.shuffles):
            rnd.shuffle(bb)
            o2, _, ru2, _ = both(V[a], bb)
            ge_f += (o2[0] or 0) >= f0
            ge_r += ru2[0] >= r0
        S = args.shuffles
        print(f"    {tag(a)} ~ {tag(b)}: n1={len(V[a])}/{nn[a]} nn, n2={len(V[b])}/{nn[b]} nn; "
              f"solape {f0:.2f} (p={(ge_f+1)/(S+1):.3f}), corrida {r0} (p={(ge_r+1)/(S+1):.3f}); "
              f"museo {mnum.get(meta[a]['quipu_id'])} / {mnum.get(meta[b]['quipu_id'])}")
        # suma totales
        sa = sum(v for v in V[a] if v is not None)
        sb = sum(v for v in V[b] if v is not None)
        print(f"      sumas nivel 1: {sa} vs {sb}; valores comunes (multiconjunto): "
              f"{sum((Counter(x for x in V[a] if x is not None) & Counter(x for x in V[b] if x is not None)).values())}")

    print(f"\nno evaluados por valores (< {MIN_VALS} no nulos): {len(noeval)}: "
          + ", ".join(sorted((meta[k]['kh'] or k) for k in noeval)))


if __name__ == "__main__":
    main()
