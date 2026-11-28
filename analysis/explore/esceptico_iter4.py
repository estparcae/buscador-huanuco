"""Escéptico · iteración 4: nulos profundos para los finalistas (H28) y Incahuasi post hoc (H31).

Solución probada: v2 tal cual (quipu/ + run.py): sin no colgantes, sin grupo 0, p condicional
(solo mezclas evaluables, mínimo 20), mezcla dentro del registro con semilla 1549.

H28 (criterios declarados antes de correr):
  Candidatos: KH0494, KH0008, KH0480, KH0131, KH0408, KH0321 (top 6 robusto) + KH0507 y KH0123.
  (1) p condicional con 2.000 mezclas (semilla 1549) para TODOS los evaluables (es rápido: se
      guardan las componentes por ventana y se re-puntúa en aritmética). p mínimo 1/2001 ≈ 0,0005.
      Familia de BH = los 90 registros con p en v2 (500 mezclas); sensibilidad: todos los que
      tienen >= 20 mezclas evaluables a 2.000. Bonferroni: p < 0,05/90 = 0,000556 (solo alcanzable
      con >= 1.799 mezclas evaluables y ninguna >= real). Se verifica que las primeras 500 mezclas
      reproducen p_mezcla de results/ranking.csv.
  (2) p_esp = (1 + #controles >= Huánuco) / (1 + N) frente a (i) las 179 permutaciones distintas de
      las 6 sumas (sin la identidad) y (ii) 500 sumas Dirichlet(1) escaladas a 3880 y redondeadas
      (semilla 2302). Solo cambian las sumas (como signature.set_model_sums).
  (3) Componentes: puntaje y p (las mismas 2.000 mezclas) con solo estructura (1,0,0), solo
      patrones (0,1,0), solo color (0,0,1), y quitando una (renormalizado: sin color 2/3,1/3,0;
      sin patrones 2/3,0,1/3; sin estructura 0,1/2,1/2). «Lleva» la señal la componente que sola
      da p < 0,05; si ninguna sola, la que tiene el p más bajo (se dice «ninguna sola»).
  Veredicto: «candidato fuerte» si q BH < 0,1 (2.000 mezclas) Y p_esp(perm) < 0,05; si no, se dice
  qué falla.

H31 (exploratorio, POST HOC: los registros de Incahuasi ya se vieron en F11):
  Incahuasi = KH0491–KH0519 presentes (KH0608–KH0630 no están en el corpus).
  (a) específicos (p_esp perm < 0,05) entre evaluables: Incahuasi vs resto, Fisher exacto.
  (b) dejar uno fuera: se quita cada registro evaluable de Incahuasi y se recalcula Fisher.
  (c) mirar en otros lados: Fisher de cada procedencia con >= 5 evaluables y una permutación de las
      etiquetas de procedencia (10.000, semilla 31) para el mínimo p sobre procedencias.
  No hay partición fuera de muestra: solo se puede reportar, no confirmar.

Uso (desde la raíz del repo): python3 explore/esceptico_iter4.py --data <corpus open-quipu/quipus>
Solo librería estándar.
"""
import argparse
import csv
import itertools
import math
import os
import random
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from quipu import load, null, signature  # noqa: E402

CANDS = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321", "KH0507", "KH0123"]
REPS, SEED_SHUF, MIN_EV, ALPHA = 2000, 1549, 20, 0.05
N_DIR, SEED_DIR = 500, 2302
N_LABEL, SEED_LABEL = 10_000, 31
ROLES = signature.ROLES
HU = dict(signature.M_SUM)
WEIGHTS = [
    ("base", (0.5, 0.25, 0.25)),
    ("solo estructura", (1.0, 0.0, 0.0)),
    ("solo patrones", (0.0, 1.0, 0.0)),
    ("solo color", (0.0, 0.0, 1.0)),
    ("sin color", (2 / 3, 1 / 3, 0.0)),
    ("sin patrones", (2 / 3, 0.0, 1 / 3)),
    ("sin estructura", (0.0, 0.5, 0.5)),
]
INCAHUASI = {f"KH{i:04d}" for i in range(491, 520)}
MISSING_INCA = [f"KH{i:04d}" for i in range(608, 631)]


def comps_of(cords):
    groups = signature.groups_of(cords)
    out = []
    for layout, assign, others in signature.windows(groups):
        r = signature.score_window(cords, groups, layout, assign, others)
        if r is not None:
            out.append((r["estructura"], r["patrones"], r["color"]))
    return out


def best_weights(cords):
    c = comps_of(cords)
    if not c:
        return None
    return tuple(max(w[0] * a + w[1] * b + w[2] * d for a, b, d in c) for _, w in WEIGHTS)


def pcond(obs, reps):
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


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


def control_models():
    base = [HU[r] for r in ROLES]
    perms = [dict(zip(ROLES, p)) for p in sorted(set(itertools.permutations(base)) - {tuple(base)})]
    rng = random.Random(SEED_DIR)
    total = sum(base)
    dirs = []
    for _ in range(N_DIR):
        g = [rng.gammavariate(1.0, 1.0) for _ in ROLES]
        s = sum(g)
        dirs.append({r: round(total * x / s) for r, x in zip(ROLES, g)})
    return perms, dirs


def hyper(k, n1, n2, K):
    return math.comb(n1, k) * math.comb(n2, K - k) / math.comb(n1 + n2, K)


def fisher(a, n1, c, n2):
    """(p una cola g1 > g2, p dos colas)."""
    K = a + c
    lo, hi = max(0, K - n2), min(K, n1)
    probs = {k: hyper(k, n1, n2, K) for k in range(lo, hi + 1)}
    p1 = sum(v for k, v in probs.items() if k >= a)
    p2 = sum(v for v in probs.values() if v <= probs[a] * (1 + 1e-9))
    return min(1.0, p1), min(1.0, p2)


def fmt(p, d=4):
    return "—" if p is None else f"{p:.{d}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    kh = {k: r["kh"] for k, r in records.items()}
    real = {k: best_weights(r["cords"]) for k, r in records.items()}
    ev = [k for k in records if real[k] is not None]
    by_kh = {kh[k]: k for k in ev}
    C = [by_kh[x] for x in CANDS]
    print(f"registros {len(records)} · evaluables {len(ev)} · no evaluados {len(records) - len(ev)}")
    # comprobación: el puntaje base coincide con signature.best_match
    bad = sum(abs(real[k][0] - signature.best_match(records[k]["cords"])[0]["score"]) > 1e-9 for k in ev)
    print(f"verificación puntaje base vs signature.best_match: {bad} discrepancias")

    # ================= H28 (1) y (3): 2.000 mezclas, todas las ponderaciones =================
    reps = null.replicate_scores({k: records[k] for k in ev}, best_weights, REPS, seed=SEED_SHUF)
    print(f"{REPS} mezclas x {len(ev)} registros en {time.time() - t0:.0f} s")
    P = {}  # P[(k, wi)] = (p, n_ev) con las 2.000
    for k in ev:
        for wi in range(len(WEIGHTS)):
            P[(k, wi)] = pcond(real[k][wi], [r[wi] if r else None for r in reps[k]])
    p500 = {k: pcond(real[k][0], [r[0] if r else None for r in reps[k][:500]])[0] for k in ev}
    fam90 = [k for k in ev if p500[k] is not None]
    rk = os.path.join(ROOT, "results/ranking.csv")
    nb = nn = 0
    if os.path.exists(rk):
        for row in csv.DictReader(open(rk, encoding="utf-8")):
            k = row["registro"]
            if k in p500 and row["p_mezcla"]:
                nn += 1
                nb += p500[k] is None or abs(p500[k] - float(row["p_mezcla"])) > 1e-3
    print(f"primeras 500 mezclas: p calculable en {len(fam90)}; vs results/ranking.csv {nb} diferencias "
          f"en {nn}")
    p2k = {k: P[(k, 0)][0] for k in ev}
    n2k = {k: P[(k, 0)][1] for k in ev}
    q90 = dict(zip(fam90, null.bh([p2k[k] if p2k[k] is not None else 1.0 for k in fam90])))
    famall = [k for k in ev if p2k[k] is not None]
    qall = dict(zip(famall, null.bh([p2k[k] for k in famall])))
    nofam = [k for k in fam90 if p2k[k] is None]
    bonf = ALPHA / len(fam90)
    print(f"BH familia v2: {len(fam90)} registros (sin p a 2.000 dentro de ella: {len(nofam)}); "
          f"sensibilidad con p a 2.000: {len(famall)} registros. Bonferroni 0,05/{len(fam90)} = {bonf:.6f}")
    print(f"  q<0,1 (familia {len(fam90)}): {sorted(kh[k] for k in fam90 if q90[k] < 0.1)}")
    print(f"  q<0,1 (familia {len(famall)}): {sorted(kh[k] for k in famall if qall[k] < 0.1)}")
    print(f"  p<0,05 a 2.000: {sum(p2k[k] < ALPHA for k in famall)}; Bonferroni: "
          f"{sorted(kh[k] for k in famall if p2k[k] < bonf)}")

    # ================= H28 (2): p_esp perm y Dirichlet =================
    perms, dirs = control_models()
    pesp_perm, pesp_dir, ge_perm, ge_dir = {}, {}, {}, {}
    for k in ev:
        wins = precompute(records[k]["cords"])
        h = best_under(wins, HU)
        assert abs(h - real[k][0]) < 1e-9
        ge_perm[k] = sum(best_under(wins, m) >= h - 1e-12 for m in perms)
        ge_dir[k] = sum(best_under(wins, m) >= h - 1e-12 for m in dirs)
        pesp_perm[k] = (1 + ge_perm[k]) / (1 + len(perms))
        pesp_dir[k] = (1 + ge_dir[k]) / (1 + len(dirs))
    vb = 0
    for m in perms[:2] + dirs[:2]:
        old = signature.set_model_sums(m)
        for k in C:
            vb += abs(signature.best_match(records[k]["cords"])[0]["score"]
                      - best_under(precompute(records[k]["cords"]), m)) > 1e-9
        signature.set_model_sums(old)
    print(f"p_esp: {len(perms)} permutaciones + {len(dirs)} Dirichlet; verificación con set_model_sums: "
          f"{vb} discrepancias")
    print(f"  global p_esp(perm)<0,05: {sum(pesp_perm[k] < ALPHA for k in ev)}/{len(ev)}; "
          f"p_esp(Dirichlet)<0,05: {sum(pesp_dir[k] < ALPHA for k in ev)}/{len(ev)} "
          f"(esperado {ALPHA * len(ev):.1f})")

    # ================= tabla H28 =================
    print("\n[H28] KH | puntaje | p 500 | p 2.000 [ev] | q BH 90 | q BH todos | Bonferroni | "
          "p_esp perm [#ge/179] | p_esp Dirichlet [#ge/500] | veredicto")
    verdicts = {}
    for k in C:
        q = q90.get(k)
        fails = []
        if q is None or q >= 0.1:
            fails.append(f"q BH {fmt(q, 3)} ≥ 0,1")
        if pesp_perm[k] >= ALPHA:
            fails.append(f"p_esp perm {pesp_perm[k]:.3f} ≥ 0,05")
        verdicts[k] = "CANDIDATO FUERTE" if not fails else "no fuerte: " + "; ".join(fails)
        print(f"{kh[k]} | {real[k][0]:.4f} | {fmt(p500[k])} | {fmt(p2k[k])} [{n2k[k]}] | {fmt(q)} | "
              f"{fmt(qall.get(k))} | {'SÍ' if p2k[k] is not None and p2k[k] < bonf else 'no'} | "
              f"{pesp_perm[k]:.4f} [{ge_perm[k]}] | {pesp_dir[k]:.4f} [{ge_dir[k]}] | {verdicts[k]}")

    print("\n[H28 (3)] componentes: p con 2.000 mezclas (puntaje real entre corchetes)")
    print("KH | " + " | ".join(n for n, _ in WEIGHTS) + " | lleva la señal")
    carry = {}
    for k in C:
        singles = [(WEIGHTS[i][0], P[(k, i)][0]) for i in (1, 2, 3)]
        sig = [n for n, p in singles if p is not None and p < ALPHA]
        if sig:
            carry[k] = " + ".join(s.replace("solo ", "") for s in sig)
        else:
            okp = [(p, n) for n, p in singles if p is not None]
            carry[k] = (f"ninguna sola (mín. {min(okp)[1].replace('solo ', '')} p {min(okp)[0]:.3f})"
                        if okp else "—")
        # componente imprescindible: al quitarla, p >= 0,05
        need = [WEIGHTS[i][0].replace("sin ", "") for i in (4, 5, 6)
                if P[(k, i)][0] is None or P[(k, i)][0] >= ALPHA]
        if need:
            carry[k] += f"; imprescindible: {', '.join(need)}"
        print(f"{kh[k]} | " + " | ".join(f"{fmt(P[(k, i)][0], 4)} [{real[k][i]:.3f}]"
                                          for i in range(len(WEIGHTS))) + f" | {carry[k]}")

    # ================= H31 =================
    print("\n[H31] Incahuasi (POST HOC, exploratorio)")
    inca_all = [k for k in records if kh[k] in INCAHUASI]
    inca = [k for k in ev if kh[k] in INCAHUASI]
    rest = [k for k in ev if kh[k] not in INCAHUASI]
    present = {kh[k] for k in records}
    print(f"  Incahuasi en el corpus: {len(inca_all)} registros (de 29 KH0491–KH0519); evaluables "
          f"{len(inca)}; no evaluados {len(inca_all) - len(inca)}. Ausentes del corpus KH0608–KH0630: "
          f"{sum(x not in present for x in MISSING_INCA)}/23")
    a = sum(pesp_perm[k] < ALPHA for k in inca)
    c = sum(pesp_perm[k] < ALPHA for k in rest)
    p1, p2 = fisher(a, len(inca), c, len(rest))
    print(f"  (a) p_esp(perm)<0,05: Incahuasi {a}/{len(inca)} vs resto {c}/{len(rest)} · Fisher una cola "
          f"{p1:.4f}, dos colas {p2:.4f}")
    print(f"      específicos de Incahuasi: {sorted(kh[k] for k in inca if pesp_perm[k] < ALPHA)}")
    ad = sum(pesp_dir[k] < ALPHA for k in inca)
    cd = sum(pesp_dir[k] < ALPHA for k in rest)
    d1, d2 = fisher(ad, len(inca), cd, len(rest))
    print(f"      con Dirichlet: {ad}/{len(inca)} vs {cd}/{len(rest)} · una cola {d1:.4f}, dos colas {d2:.4f}")
    ap_ = sum(p2k[k] is not None and p2k[k] < ALPHA for k in inca)
    cp_ = sum(p2k[k] is not None and p2k[k] < ALPHA for k in rest)
    m1, m2 = fisher(ap_, len(inca), cp_, len(rest))
    print(f"      p mezcla 2.000 < 0,05: {ap_}/{len(inca)} vs {cp_}/{len(rest)} · una cola {m1:.4f}, "
          f"dos colas {m2:.4f}")
    print("  (b) dejar uno fuera (Fisher una cola / dos colas):")
    loo = []
    for k in inca:
        sub = [x for x in inca if x != k]
        aa = sum(pesp_perm[x] < ALPHA for x in sub)
        l1, l2 = fisher(aa, len(sub), c, len(rest))
        loo.append(l1)
        print(f"      sin {kh[k]} (p_esp {pesp_perm[k]:.3f}): {aa}/{len(sub)} · {l1:.4f} / {l2:.4f}"
              f"{'  <- pierde p<0,05' if l1 >= ALPHA else ''}")
    print(f"      sobrevive (una cola < 0,05) en {sum(p < ALPHA for p in loo)}/{len(loo)}; máx p {max(loo):.4f}")
    # (c) mirar en otros lados
    prov = {k: (records[k]["provenance"] or "(sin procedencia)") for k in ev}
    for k in inca:
        prov[k] = "Incahuasi (KH0491–KH0519)"
    cnt = Counter(prov[k] for k in ev)
    groups = [g for g, n in cnt.items() if n >= 5]
    spec = {k: pesp_perm[k] < ALPHA for k in ev}

    def minp(labels):
        best = (2.0, "")
        for g in groups:
            ing = [k for k in ev if labels[k] == g]
            out = [k for k in ev if labels[k] != g]
            pp = fisher(sum(spec[x] for x in ing), len(ing), sum(spec[x] for x in out), len(out))[0]
            best = min(best, (pp, g))
        return best
    print(f"  (c) procedencias con >= 5 evaluables ({len(groups)}):")
    for g in sorted(groups, key=lambda g: -cnt[g]):
        ing = [k for k in ev if prov[k] == g]
        out = [k for k in ev if prov[k] != g]
        s = sum(spec[x] for x in ing)
        pp = fisher(s, len(ing), sum(spec[x] for x in out), len(out))[0]
        print(f"      {g}: {s}/{len(ing)} · una cola {pp:.4f}")
    obs_min, obs_g = minp(prov)
    rng = random.Random(SEED_LABEL)
    labs = [prov[k] for k in ev]
    ge = 0
    for _ in range(N_LABEL):
        rng.shuffle(labs)
        ge += minp(dict(zip(ev, labs)))[0] <= obs_min + 1e-12
    print(f"      mínimo observado {obs_min:.4f} ({obs_g}); p corregido por mirar en {len(groups)} "
          f"procedencias (permutación de etiquetas, {N_LABEL}): {(1 + ge) / (1 + N_LABEL):.4f}")
    print(f"\ntiempo total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
