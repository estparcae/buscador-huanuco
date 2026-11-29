"""H07 · Cuerdas de bloque: ¿alguna cuerda del registro vale la suma de un bloque del modelo?

Criterio (declarado antes, STATE.md iter 2 01:08):
  - Registro sin cuerdas no colgantes de nivel 1 (T, TPA, M, K, PA, X, A–F), como F2. Con eso se
    calcula la mejor ventana (quipu.signature.best_match). Solo cuentan los registros evaluables.
  - Sumas objetivo en la mejor ventana: estatal = g1+g2+g6, local = g3+g4+g7, total = estatal+local,
    y los subtotales internos g1+g2 y g3+g4.
  - Cuerdas candidatas: TODAS las cuerdas del registro con valor disponible, de cualquier nivel:
    colgantes (nivel 1), subsidiarias (nivel ≥ 2), no colgantes de nivel 1 (T, TPA, M, …) y las
    cuerdas sobre la principal (nivel -1, -2, -3), que load.py no carga y aquí se leen de la DB.
  - Coincidencia: |valor − suma| ≤ 2 % de la suma, con suma > 0. Se excluyen las cuerdas que forman
    parte de la suma (las colgantes de los grupos sumados y todo lo que cuelga de ellas).
  - Variante informada aparte: suma ≥ 20 (con sumas chicas el ±2 % es una igualdad trivial).
Nulo: 200 mezclas por registro de las colgantes de nivel 1 (quipu.null.shuffled: valor, color y
subsidiarias viajan juntos; las posiciones conservan grupo y espaciado). Las no colgantes y las
cuerdas de nivel < 0 quedan fijas. En cada mezcla se recalcula la mejor ventana y el mismo chequeo.
  - p por registro = (1 + #mezclas con ≥ tantas sumas acertadas como el real) / 201.
  - Global: registros con ≥ 1 acierto, real frente a la distribución de las 200 mezclas.

Uso: python3 explore/h07_cuerdas_de_bloque.py --data <corpus>/quipus [--reps 200]
"""
import argparse
import os
import random
import sqlite3
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quipu import load, null, signature  # noqa: E402

EXCL = {"T", "TPA", "M", "K", "PA", "X", "A", "B", "C", "D", "E", "F"}
SEED = 1549
TOL = 0.02
TARGETS = {"estatal": (1, 2, 6), "local": (3, 4, 7), "total": (1, 2, 3, 4, 6, 7),
           "g1+g2": (1, 2), "g3+g4": (3, 4)}


def all_cords(db):
    """Todas las cuerdas por registro (cualquier nivel) y el árbol de hijos."""
    con = sqlite3.connect(db)
    by_rec = defaultdict(list)
    kids = defaultdict(list)
    for cid, qid, ri, lvl, par, order, v, vs, cls in con.execute(
            "select cord_id, quipu_id, record_index, okr_level, parent_cord_id, recorded_order, "
            "total_value, value_status, okr_classification from cord"):
        by_rec[f"{qid}#{ri}"].append({"cord_id": cid, "level": lvl, "parent": par, "order": order,
                                      "value": v if vs == "available" else None, "cls": cls})
        if par:
            kids[par].append(cid)
    return by_rec, kids


def descendants(cid, kids):
    out, stack = set(), [cid]
    while stack:
        x = stack.pop()
        out.add(x)
        stack.extend(kids.get(x, []))
    return out


def kind(c):
    if c["level"] < 0:
        return f"nivel {c['level']}"
    if c["level"] >= 2:
        return "subsidiaria"
    if c["cls"] in EXCL:
        return f"no colgante {c['cls']}"
    return "colgante"


def check(best, cand, kids, min_sum=1):
    """Aciertos: [(objetivo, suma, cuerda)] en la mejor ventana."""
    groups = best["groups"]
    hits = []
    for name, roles in TARGETS.items():
        s = sum(groups[best["assign"][r]]["sum"] for r in roles)
        if s < min_sum:
            continue
        own = set()
        for r in roles:
            for c in groups[best["assign"][r]]["cords"]:
                own |= descendants(c["cord_id"], kids)
        for c in cand:
            if c["value"] is None or c["cord_id"] in own:
                continue
            if abs(c["value"] - s) <= TOL * s:
                hits.append((name, s, c))
    return hits


def n_targets(hits):
    return len({h[0] for h in hits})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=200)
    a = ap.parse_args()
    db = os.path.join(a.data, "medium/quipus.sqlite")
    recs, _ = load.load(db)
    cand_by, kids = all_cords(db)

    pend = {}
    fixed_excl = {}
    for k, r in recs.items():
        cs = [c for c in r["cords"] if c["classification"] not in EXCL]
        if cs:
            pend[k] = cs
            fixed_excl[k] = [c for c in r["cords"] if c["classification"] in EXCL]
    real = {}
    status = Counter()
    for k, cs in pend.items():
        b, ok, inc = signature.best_match(cs)
        if b:
            real[k] = b
        else:
            status["menos de 6 grupos" if ok + inc == 0 else "grupos con valores vacíos"] += 1
    status["sin colgantes de nivel 1"] = len(recs) - len(pend)
    ev = sorted(real)
    neg = Counter(kind(c) for k in ev for c in cand_by[k] if c["level"] < 0)
    print(f"registros {len(recs)} · evaluables sin no colgantes {len(ev)} · no evaluados {dict(status)}")
    print(f"cuerdas de nivel < 0 en evaluables: {dict(neg)} (en {sum(1 for k in ev if any(c['level'] < 0 for c in cand_by[k]))} registros)")

    for min_sum, label in ((1, "suma > 0"), (20, "suma ≥ 20")):
        rng = random.Random(SEED)
        real_hits = {k: check(real[k], cand_by[k], kids, min_sum) for k in ev}
        real_n = {k: n_targets(real_hits[k]) for k in ev}
        ge = Counter()
        glob = []
        by_target_null = Counter()
        for _ in range(a.reps):
            cnt = 0
            for k in ev:
                sh = null.shuffled(pend[k], rng)
                b, _, _ = signature.best_match(sh)
                n = 0
                if b:
                    h = check(b, cand_by[k], kids, min_sum)
                    n = n_targets(h)
                    for t in {x[0] for x in h}:
                        by_target_null[t] += 1
                cnt += n > 0
                if n >= real_n[k] and real_n[k] > 0:
                    ge[k] += 1
            glob.append(cnt)
        obs = sum(real_n[k] > 0 for k in ev)
        mean = sum(glob) / len(glob)
        p_glob = (1 + sum(g >= obs for g in glob)) / (1 + a.reps)
        print(f"\n=== {label} · tolerancia ±{TOL:.0%} ===")
        print(f"registros con ≥1 cuerda de bloque: real {obs} de {len(ev)} · mezclas media {mean:.1f} "
              f"(mín {min(glob)}, máx {max(glob)}) · p global {p_glob:.3f}")
        rt = Counter(t for k in ev for t in {h[0] for h in real_hits[k]})
        print("por objetivo (registros): real " + ", ".join(f"{t} {rt[t]}" for t in TARGETS)
              + " · mezclas media " + ", ".join(f"{t} {by_target_null[t] / a.reps:.1f}" for t in TARGETS))
        print("registros con aciertos (p = parte de mezclas con ≥ tantos objetivos acertados):")
        for k in sorted([k for k in ev if real_n[k]], key=lambda k: (ge[k], k)):
            p = (1 + ge[k]) / (1 + a.reps)
            print(f" {recs[k]['kh']} ({k}) puntaje {real[k]['score']:.4f} {real[k]['layout']} · "
                  f"objetivos {real_n[k]} · p {p:.3f}")
            seen = set()
            for name, s, c in real_hits[k]:
                key = (name, c["cord_id"])
                if key in seen:
                    continue
                seen.add(key)
                print(f"    {name} = {s} ← cuerda {c['cord_id']} (orden {c['order']}, {kind(c)}) valor {c['value']}")
    print(f"\nréplicas {a.reps}, semilla {SEED}")


if __name__ == "__main__":
    main()
