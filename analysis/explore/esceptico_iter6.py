"""Escéptico · iteración 6: H34, variante sin color (sensibilidad declarada).

Solución probada: v2 tal cual (quipu/ + run.py): sin no colgantes, sin grupo 0, p condicional
(solo mezclas evaluables, mínimo 20), mezcla dentro del registro con semilla 1549.

Criterio (STATE.md, H34, declarado antes de correr):
  Los colores de QU1001 vienen de la reconstrucción moderna (F27) y F20 mostró que KH0494 y KH0008 dependen del color fino.
  Variantes (se cambian signature.W_STRUCT / W_PATTERN / W_COLOR en tiempo de ejecución):
    v2              0,50 / 0,25 / 0,25 (referencia, reproduce results/ranking.csv)
    sin color       0,67 / 0,33 / 0    (patrones = media de los 6 rasgos de v2)
    sin color estr. 0,67 / 0,33 / 0    y además los patrones sin 'series3' ni 'mezcla_extremos'
                                        (los dos rasgos que usan color): media de 4 rasgos.
  Para cada variante:
    - mismo p condicional: 500 mezclas para todos (semilla 1549), 2.000 para los 8 candidatos
      (las 2.000 son las mismas mezclas: las primeras 500 son las de run.py);
    - BH sobre los registros con p (p a 2.000 para los 8, a 500 para el resto);
    - p_esp = (1 + #permutaciones con puntaje >= Huánuco) / 180 frente a las 179 permutaciones
      distintas de las 6 sumas (solo cambian prop y exactos de la estructura);
    - top 10 validado por puntaje; un candidato «no depende del color» si en la variante sigue
      con p < 0,05 y p_esp < 0,05;
    - registros nuevos validados que no estaban entre los 13 de v2 (procedencia y tamaño de ventana);
    - conteo global real vs mezclado (500) con el umbral del 5.º puesto validado.
  Un registro sin p (menos de 20 mezclas evaluables) se cuenta aparte: no se valida.

Uso (desde la raíz del repo): python3 explore/esceptico_iter6.py --data <corpus open-quipu/quipus>
Solo librería estándar.
"""
import argparse
import csv
import itertools
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from quipu import load, null, signature  # noqa: E402

CANDS = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321", "KH0123", "KH0507"]
REPS_ALL, REPS_CAND, SEED_SHUF, MIN_EV, ALPHA = 500, 2000, 1549, 20, 0.05
ROLES = signature.ROLES
HU = dict(signature.M_SUM)
COLOR_FEATS = ("series3", "mezcla_extremos")
STRICT_KEYS = [k for k in signature.M_FEATS if k not in COLOR_FEATS]
# (nombre, pesos, patrones estrictos)
VARIANTS = [
    ("v2", (0.5, 0.25, 0.25), False),
    ("sin color", (0.67, 0.33, 0.0), False),
    ("sin color estricto", (0.67, 0.33, 0.0), True),
]


def strict_pattern(feats):
    return 1 - sum(abs(feats[k] - signature.M_FEATS[k]) for k in STRICT_KEYS) / len(STRICT_KEYS)


def windows_of(cords):
    """Por ventana: componentes y lo necesario para re-puntuar con otras sumas del modelo."""
    groups = signature.groups_of(cords)
    out = []
    for layout, assign, others in signature.windows(groups):
        r = signature.score_window(cords, groups, layout, assign, others)
        if r is None:
            continue
        sums = [r["sums"][x] for x in ROLES]
        out.append({
            "struct": r["estructura"], "pat": r["patrones"], "pat_s": strict_pattern(r["feats"]),
            "color": r["color"], "prop": r["proporcion"], "exact": r["exactos"],
            "sums": sums, "tot": sum(sums), "span": r["span"], "assign": r["assign"],
            "others": r["others"], "layout": layout, "ngroups": len(r["assign"]) + len(r["others"]),
        })
    return out


def wscore(w, var):
    (ws, wp, wc), strict = var[1], var[2]
    return ws * w["struct"] + wp * (w["pat_s"] if strict else w["pat"]) + wc * w["color"]


def best_all(cords):
    ws = windows_of(cords)
    if not ws:
        return None
    return tuple(max(wscore(w, v) for w in ws) for v in VARIANTS)


def best_under(wins, var, model):
    ws_ = var[1][0]
    m = [model[r] for r in ROLES]
    mt = sum(m)
    mp = [v / mt for v in m]
    best = None
    for w in wins:
        fixed = wscore(w, var) - ws_ * (0.55 * w["prop"] + 0.1 * w["exact"])
        prop = 1 - 0.5 * sum(abs(s / w["tot"] - q) for s, q in zip(w["sums"], mp))
        exact = sum(s == v for s, v in zip(w["sums"], m)) / 6
        sc = fixed + ws_ * (0.55 * prop + 0.1 * exact)
        if best is None or sc > best:
            best = sc
    return best


def pcond(obs, reps):
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def fmt(p, d=4):
    return "—" if p is None else f"{p:.{d}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    kh = {k: r["kh"] for k, r in records.items()}
    wins = {k: windows_of(r["cords"]) for k, r in records.items()}
    ev = [k for k in records if wins[k]]
    real = {k: tuple(max(wscore(w, v) for w in wins[k]) for v in VARIANTS) for k in ev}
    by_kh = {kh[k]: k for k in ev}
    C = [by_kh[x] for x in CANDS]
    print(f"registros {len(records)} · evaluables {len(ev)} · no evaluados {len(records) - len(ev)}")

    # verificación: monkeypatch de los pesos en signature y best_match
    bad = 0
    old = (signature.W_STRUCT, signature.W_PATTERN, signature.W_COLOR)
    for vi, (name, w, strict) in enumerate(VARIANTS):
        if strict:
            continue
        signature.W_STRUCT, signature.W_PATTERN, signature.W_COLOR = w
        bad += sum(abs(real[k][vi] - signature.best_match(records[k]["cords"])[0]["score"]) > 1e-9 for k in ev)
    signature.W_STRUCT, signature.W_PATTERN, signature.W_COLOR = old
    print(f"verificación con signature.W_* parcheados (v2 y sin color): {bad} discrepancias")

    # v2 de referencia: los 13 validados de results/ranking.csv
    v2_valid, v2_p = set(), {}
    for row in csv.DictReader(open(os.path.join(ROOT, "results/ranking.csv"), encoding="utf-8")):
        if row["p_mezcla"]:
            v2_p[row["registro"]] = float(row["p_mezcla"])
            if float(row["p_mezcla"]) < ALPHA:
                v2_valid.add(row["registro"])
    print(f"v2 (results/ranking.csv): {len(v2_p)} con p, {len(v2_valid)} validados")

    # mezclas: 2.000 réplicas para todos (las primeras 500 = run.py); se usan 500 salvo en los 8
    reps = null.replicate_scores({k: records[k] for k in ev}, best_all, REPS_CAND, seed=SEED_SHUF)
    print(f"{REPS_CAND} mezclas x {len(ev)} registros en {time.time() - t0:.0f} s")

    perms = [dict(zip(ROLES, p)) for p in
             sorted(set(itertools.permutations([HU[r] for r in ROLES])) - {tuple(HU[r] for r in ROLES)})]
    assert len(perms) == 179

    summary = {}
    for vi, var in enumerate(VARIANTS):
        name = var[0]
        P, NEV = {}, {}
        for k in ev:
            n = REPS_CAND if k in C else REPS_ALL
            P[k], NEV[k] = pcond(real[k][vi], [r[vi] if r else None for r in reps[k][:n]])
        p500 = {k: pcond(real[k][vi], [r[vi] if r else None for r in reps[k][:REPS_ALL]])[0] for k in ev}
        fam = [k for k in ev if P[k] is not None]
        nop = [k for k in ev if P[k] is None]
        q = dict(zip(fam, null.bh([P[k] for k in fam])))
        valid = [k for k in fam if P[k] < ALPHA]
        if vi == 0:
            diff = sum(p500[k] is None or abs(p500[k] - v2_p[k]) > 1e-3 for k in v2_p if k in p500)
            print(f"\n(verificación) v2 a 500 vs results/ranking.csv: {diff} diferencias de p")
        # p_esp para los 8 y para los validados
        pesp, ge = {}, {}
        for k in set(C) | set(valid):
            h = best_under(wins[k], var, HU)
            assert abs(h - real[k][vi]) < 1e-9
            ge[k] = sum(best_under(wins[k], var, m) >= h - 1e-12 for m in perms)
            pesp[k] = (1 + ge[k]) / (1 + len(perms))
        ranked = sorted(valid, key=lambda k: -real[k][vi])
        print(f"\n===== variante «{name}» (pesos {var[1]}, patrones {'4 rasgos' if var[2] else '6 rasgos'}) =====")
        print(f"evaluables {len(ev)} · con p {len(fam)} · sin p (mezclas insuficientes) {len(nop)} · "
              f"validados (p < 0,05) {len(valid)} (v2: {len(v2_valid)}) · q < 0,1: "
              f"{sorted(kh[k] for k in fam if q[k] < 0.1)}")
        print(f"validados a 500 para todos (sin 2.000 en los 8): {sum(p500[k] is not None and p500[k] < ALPHA for k in ev)}")
        print("\n[candidatos] KH | puntaje | p (2.000) [ev] | q BH | p_esp [#ge/179] | no depende del color")
        verd = {}
        for k in C:
            ok = P[k] is not None and P[k] < ALPHA and pesp[k] < ALPHA
            fails = []
            if P[k] is None or P[k] >= ALPHA:
                fails.append(f"p {fmt(P[k], 3)}")
            if pesp[k] >= ALPHA:
                fails.append(f"p_esp {pesp[k]:.3f}")
            verd[k] = "SÍ" if ok else "no (" + ", ".join(fails) + ")"
            print(f"{kh[k]} | {real[k][vi]:.4f} | {fmt(P[k])} [{NEV[k]}] | {fmt(q.get(k), 3)} | "
                  f"{pesp[k]:.3f} [{ge[k]}] | {verd[k]}")
        print("\n[top 10 validado por puntaje] # | KH | procedencia | puntaje | p [mezclas] | q | p_esp | en v2")
        for i, k in enumerate(ranked[:10], 1):
            print(f"{i} | {kh[k]} | {records[k]['provenance'] or 'sin dato'} | {real[k][vi]:.4f} | "
                  f"{fmt(P[k])} [{REPS_CAND if k in C else REPS_ALL}] | {fmt(q[k], 3)} | {pesp[k]:.3f} | "
                  f"{'sí' if k in v2_valid else 'NUEVO'}")
        new = [k for k in ranked if k not in v2_valid]
        lost = sorted(kh[k] for k in v2_valid if k not in valid)
        print(f"\nnuevos validados (no estaban entre los 13 de v2): {len(new)}; salen de v2: {lost}")
        for k in new:
            w = max(wins[k], key=lambda x: wscore(x, var))
            lo, hi = w["span"]
            print(f"  NUEVO {kh[k]} ({k}) · procedencia {records[k]['provenance'] or 'sin dato'} · museo "
                  f"{records[k]['museum']} · {len(records[k]['cords'])} colgantes · ventana {w['layout']} "
                  f"de {w['ngroups']} grupos y {hi - lo + 1} cuerdas · sumas {w['sums']} · puntaje "
                  f"{real[k][vi]:.4f} · p {fmt(P[k])} · q {fmt(q[k], 3)} · p_esp {pesp[k]:.3f} · "
                  f"p v2 {fmt(v2_p.get(k))}")
        # conteo global con el umbral del 5.º puesto validado (500 mezclas)
        th5 = real[ranked[4]][vi]
        n_real = sum(real[k][vi] >= th5 - 1e-12 for k in ev)
        per = [sum(1 for k in ev if reps[k][i] is not None and reps[k][i][vi] >= th5 - 1e-12)
               for i in range(REPS_ALL)]
        pg = (1 + sum(x >= n_real for x in per)) / (1 + REPS_ALL)
        per5 = (1 + sum(x >= 5 for x in per)) / (1 + REPS_ALL)
        print(f"\nglobal, umbral del 5.º validado ({kh[ranked[4]]}, {th5:.4f}): reales >= umbral {n_real} "
              f"(validados 5) vs mezcla media {statistics.mean(per):.1f} (p95 "
              f"{sorted(per)[int(0.95 * len(per)) - 1]}); p global {pg:.3f} (con 5 reales, como run.py: {per5:.3f})")
        summary[name] = {"valid": len(valid), "verd": verd}

    print("\n===== resumen: «no depende del color» (p < 0,05 y p_esp < 0,05) =====")
    print("KH | " + " | ".join(v[0] for v in VARIANTS))
    for k in C:
        print(f"{kh[k]} | " + " | ".join(summary[v[0]]["verd"][k] for v in VARIANTS))
    print(f"\ntiempo total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
