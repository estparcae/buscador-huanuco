"""H30 · Control positivo: ¿la firma de Huánuco distingue quipus administrativos?

Criterio (declarado antes de correr, iter 3):
  Conjunto administrativo A (solo las fichas presentes en el corpus):
    - Puruchuco/Huaquerones: KH0297–KH0319 y KH0404
    - Incahuasi: KH0491–KH0519 y KH0608–KH0630
    - Santa: KH0323–KH0328
  Resto R = todos los demás registros. Solución v2 tal cual (load.load por defecto:
  sin no colgantes, sin grupo 0; p condicional con >= 20 mezclas evaluables, 500 mezclas,
  semilla 1549, igual que run.py).
  Comparaciones A vs R:
    (i)   parte de los evaluables con p condicional < 0,05 (las «mezclas insuficientes»
          cuentan como no significativas; sensibilidad: solo los que tienen p) · Fisher exacto;
    (ii)  puntaje medio de la firma entre evaluables · permutación de etiquetas,
          10.000 permutaciones, semilla 30;
    (iii) parte de los evaluables con p_esp < 0,05 frente a las 179 permutaciones de las
          sumas (conjunto completo sin la identidad) · Fisher exacto;
    (iv)  parte de registros evaluables · Fisher exacto.
  La firma «captura el género» si A supera a R con p < 0,05 (una cola, A > R) en (i) o (ii).
  También por subconjunto (cada uno contra R) y la lista de miembros de A con p < 0,05.
  Exploratorio (secundario): lotes con procedencia exacta «Ica» o «Paracas» (L) frente a A.

Uso: python3 explore/h30_control_positivo.py --data <corpus>   (raíz de open-quipu/quipus)
"""
import argparse
import itertools
import math
import os
import random
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "explore"))

from quipu import load, null, signature  # noqa: E402
from h23_nulo_especifico import best_under, precompute  # noqa: E402

REPS, SEED_SHUF, MIN_EVAL = 500, 1549, 20
N_PERM_TEST, SEED_TEST = 10_000, 30
ALPHA = 0.05


def kh_range(a, b):
    return {f"KH{i:04d}" for i in range(a, b + 1)}


SUBSETS = {
    "Puruchuco/Huaquerones": kh_range(297, 319) | {"KH0404"},
    "Incahuasi": kh_range(491, 519) | kh_range(608, 630),
    "Santa": kh_range(323, 328),
}


def perm_models():
    base = [signature.M_SUM[r] for r in signature.ROLES]
    perms = sorted(set(itertools.permutations(base)) - {tuple(base)})
    return [dict(zip(signature.ROLES, p)) for p in perms]


def hyper(k, n1, n2, K):
    N = n1 + n2
    return math.comb(n1, k) * math.comb(n2, K - k) / math.comb(N, K)


def fisher(a, n1, c, n2):
    """a de n1 en el grupo 1, c de n2 en el grupo 2. Devuelve (p una cola g1 > g2, p dos colas)."""
    K = a + c
    lo, hi = max(0, K - n2), min(K, n1)
    probs = {k: hyper(k, n1, n2, K) for k in range(lo, hi + 1)}
    p1 = sum(v for k, v in probs.items() if k >= a)
    p2 = sum(v for v in probs.values() if v <= probs[a] * (1 + 1e-9))
    return min(1.0, p1), min(1.0, p2)


def perm_mean(xa, xr, n, seed):
    """Permutación de etiquetas de la diferencia de medias. (p una cola A > R, p dos colas)."""
    obs = statistics.mean(xa) - statistics.mean(xr)
    pool = list(xa) + list(xr)
    na = len(xa)
    rng = random.Random(seed)
    ge = ge2 = 0
    for _ in range(n):
        rng.shuffle(pool)
        d = statistics.mean(pool[:na]) - statistics.mean(pool[na:])
        ge += d >= obs - 1e-12
        ge2 += abs(d) >= abs(obs) - 1e-12
    return obs, (1 + ge) / (1 + n), (1 + ge2) / (1 + n)


def pct(a, n):
    return f"{a}/{n} ({100 * a / n:.1f} %)" if n else f"{a}/0 (—)"


def compare(name_a, A, name_b, B, rec, test_seed):
    ev_a = [k for k in A if rec[k]["ev"]]
    ev_b = [k for k in B if rec[k]["ev"]]
    print(f"\n== {name_a} (n={len(A)}) vs {name_b} (n={len(B)}) ==")
    # (iv)
    p1, p2 = fisher(len(ev_a), len(A), len(ev_b), len(B))
    print(f" (iv) evaluables: {pct(len(ev_a), len(A))} vs {pct(len(ev_b), len(B))} · Fisher "
          f"una cola (A>B) p={p1:.4f}, dos colas p={p2:.4f}")
    out = {"iv": (p1, p2)}
    if not ev_a or not ev_b:
        print("   sin evaluables en un lado: (i)-(iii) no se calculan")
        return out
    # (i)
    sa = sum(rec[k]["p"] is not None and rec[k]["p"] < ALPHA for k in ev_a)
    sb = sum(rec[k]["p"] is not None and rec[k]["p"] < ALPHA for k in ev_b)
    p1, p2 = fisher(sa, len(ev_a), sb, len(ev_b))
    out["i"] = (p1, p2)
    print(f" (i)  p mezcla < 0,05 entre evaluables: {pct(sa, len(ev_a))} vs {pct(sb, len(ev_b))} · "
          f"Fisher una cola p={p1:.4f}, dos colas p={p2:.4f}")
    wa = [k for k in ev_a if rec[k]["p"] is not None]
    wb = [k for k in ev_b if rec[k]["p"] is not None]
    if wa and wb:
        q1, q2 = fisher(sa, len(wa), sb, len(wb))
        print(f"      sensibilidad (solo con p): {pct(sa, len(wa))} vs {pct(sb, len(wb))} · "
              f"una cola p={q1:.4f}, dos colas p={q2:.4f}")
    # (ii)
    xa = [rec[k]["score"] for k in ev_a]
    xb = [rec[k]["score"] for k in ev_b]
    d, p1, p2 = perm_mean(xa, xb, N_PERM_TEST, test_seed)
    out["ii"] = (p1, p2)
    print(f" (ii) puntaje medio: {statistics.mean(xa):.4f} vs {statistics.mean(xb):.4f} "
          f"(dif {d:+.4f}) · permutación {N_PERM_TEST} una cola p={p1:.4f}, dos colas p={p2:.4f}")
    # (iii)
    ea = sum(rec[k]["pesp"] < ALPHA for k in ev_a)
    eb = sum(rec[k]["pesp"] < ALPHA for k in ev_b)
    p1, p2 = fisher(ea, len(ev_a), eb, len(ev_b))
    out["iii"] = (p1, p2)
    print(f" (iii) p_esp < 0,05 (179 perm.): {pct(ea, len(ev_a))} vs {pct(eb, len(ev_b))} · "
          f"Fisher una cola p={p1:.4f}, dos colas p={p2:.4f}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(a.data, "medium/quipus.sqlite"))

    real = {k: signature.best_match(r["cords"])[0] for k, r in records.items()}
    evaluable = [k for k in records if real[k]]
    fn = lambda cords: (signature.best_match(cords)[0] or {}).get("score")
    reps = null.replicate_scores({k: records[k] for k in evaluable}, fn, REPS, seed=SEED_SHUF)
    print(f"{len(records)} registros · evaluables {len(evaluable)} · {REPS} mezclas en {time.time() - t0:.0f} s")

    models = perm_models()
    rec = {}
    for k, r in records.items():
        d = {"kh": r["kh"], "prov": r["provenance"] or "", "ev": bool(real[k]), "p": None,
             "n_ok": 0, "score": None, "pesp": None}
        if real[k]:
            obs = real[k]["score"]
            ok = [s for s in reps[k] if s is not None]
            d.update(score=obs, n_ok=len(ok))
            if len(ok) >= MIN_EVAL:
                d["p"] = (1 + sum(s >= obs for s in ok)) / (1 + len(ok))
            wins = precompute(r["cords"])
            hu = best_under(wins, dict(signature.M_SUM))
            assert abs(hu - obs) < 1e-9
            ge = sum(best_under(wins, m) >= hu - 1e-12 for m in models)
            d["pesp"] = (1 + ge) / (1 + len(models))
        rec[k] = d
    print(f"p_esp contra {len(models)} permutaciones de las sumas (conjunto completo sin identidad)")

    # Verificación contra results/ranking.csv (p de run.py, misma semilla y orden)
    rk = os.path.join(ROOT, "results/ranking.csv")
    if os.path.exists(rk):
        import csv
        bad = n = 0
        for row in csv.DictReader(open(rk, encoding="utf-8")):
            k = row["registro"]
            if k in rec and row["p_mezcla"]:
                n += 1
                bad += rec[k]["p"] is None or abs(rec[k]["p"] - float(row["p_mezcla"])) > 1e-3
        print(f"verificación contra results/ranking.csv: {bad} diferencias de p en {n} registros")

    sub_of = {}
    for name, khs in SUBSETS.items():
        for k, d in rec.items():
            if d["kh"] in khs:
                sub_of[k] = name
    A = [k for k in rec if k in sub_of]
    R = [k for k in rec if k not in sub_of]
    print("\nConjunto A (presentes en el corpus):")
    for name, khs in SUBSETS.items():
        ks = [k for k in A if sub_of[k] == name]
        present = {rec[k]["kh"] for k in ks}
        provs = sorted({rec[k]["prov"] for k in ks})
        print(f"  {name}: {len(ks)} registros de {len(khs)} KH declarados; ausentes "
              f"{len(khs - present)}; procedencias en el corpus: {provs}")

    res = compare("A administrativo", A, "R resto", R, rec, SEED_TEST)
    hit = any(res.get(x, (1, 1))[0] < ALPHA for x in ("i", "ii"))
    print(f"\nCRITERIO (A > R con p < 0,05 en (i) o (ii)): {'SE CUMPLE' if hit else 'NO SE CUMPLE'}")

    print("\n-- Por subconjunto (cada uno contra R) --")
    for i, name in enumerate(SUBSETS):
        compare(name, [k for k in A if sub_of[k] == name], "R resto", R, rec, SEED_TEST + 1 + i)

    print("\n-- Miembros de A evaluables --")
    for k in sorted([k for k in A if rec[k]["ev"]], key=lambda k: rec[k]["kh"]):
        d = rec[k]
        ps = f"{d['p']:.3f}" if d["p"] is not None else "mezclas insuficientes"
        flag = []
        if d["p"] is not None and d["p"] < ALPHA:
            flag.append("p<0,05")
        if d["pesp"] < ALPHA:
            flag.append("p_esp<0,05")
        print(f"  {d['kh']} ({k}, {sub_of[k]}) puntaje {d['score']:.4f} · p mezcla {ps} "
              f"({d['n_ok']}/{REPS} evaluables) · p_esp {d['pesp']:.4f} {' '.join(flag)}")
    print("\n-- Miembros de A no evaluados --")
    from collections import Counter
    why = Counter()
    for k in A:
        if not rec[k]["ev"]:
            ng = len(signature.groups_of(records[k]["cords"]))
            why[(sub_of[k], "menos de 6 grupos" if ng < 6 else "grupos con valores vacíos")] += 1
    for (s, w), c in sorted(why.items()):
        print(f"  {s}: {w} {c}")

    print("\n== EXPLORATORIO: lotes «Ica» y «Paracas» (procedencia exacta) vs A ==")
    L = [k for k in R if rec[k]["prov"] in ("Ica", "Paracas")]
    compare("L Ica+Paracas", L, "A administrativo", A, rec, SEED_TEST + 10)
    lev = [k for k in L if rec[k]["ev"] and rec[k]["p"] is not None and rec[k]["p"] < ALPHA]
    print(f"  L con p<0,05: {sorted(rec[k]['kh'] for k in lev)}")
    print(f"\ntiempo total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
