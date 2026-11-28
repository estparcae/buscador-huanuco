"""H06 · Re-agrupar por posición medida (ATTACH_POS) los registros con menos de 6 grupos.

SENSIBILIDAD: no reemplaza la solución v2.

Criterio (fijado antes de ver resultados, STATE.md iter 3): para cada registro con < 6 grupos
registrados, las colgantes de nivel 1 (filtros de v2: sin no colgantes, sin grupo 0) se cortan en
grupos donde
  (a) la distancia medida entre colgantes consecutivas (ATTACH_POS de Large) supera la mediana de
      distancias del registro + 1,0 cm, o
  (b) cambia la familia de color dominante Y la distancia supera la mediana (el color solo nunca corta).
Si ATTACH_POS falta en > 20 % de las colgantes del registro, el registro queda sin evaluar.
Después: la misma firma (quipu.signature.best_match con los grupos nuevos) y el mismo p condicional
(500 mezclas, semilla 1549, >= 20 mezclas evaluables), q de Benjamini-Hochberg y comparación con el
top 10 de results/ranking.csv. Control: en los registros con >= 6 grupos registrados se compara la
regla con los cortes registrados (precisión y exhaustividad de las posiciones de corte).

Lectura de ATTACH_POS (un vacío no es cero):
  A (principal)  vacío = falta. Un 0 en nivel 1 es la posición por defecto: si todas las colgantes de
                 un registro tienen el mismo valor (p. ej., todas 0), la posición no se midió y
                 cuentan como faltantes.
  B (sensibilidad) el 0 se toma como medido; solo el vacío falta.

Uso: python3 explore/h06_reagrupar.py --data <corpus>/quipus [--reps 500]
"""
import argparse
import csv
import os
import random
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quipu import colors, load, null, signature  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 1549
MIN_EVAL_REPS = 20
MAX_MISSING = 0.20
GAP_CM = 1.0


def load_attach(data):
    """{(namespace, cord_id numérico): ATTACH_POS (float) o None si vacío}, más conteos de nivel 1."""
    out, stats = {}, {}
    for ns, fn in (("okr", "okr_cord.csv"), ("as1_as9", "as1_as9_cord.csv")):
        c = Counter()
        with open(os.path.join(data, "large", "csv", fn), encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                v = r["ATTACH_POS"].strip()
                val = float(v) if v != "" else None
                out[(ns, r["CORD_ID"].strip())] = val
                if r["CORD_LEVEL"].strip() == "1":
                    c["vacio" if val is None else ("cero" if val == 0 else "positivo")] += 1
        stats[ns] = dict(c)
    return out, stats


def key_of(cord_id):
    ns, _, num = cord_id.split(":")
    return ns, num


def positions(cords, attach, reading):
    pos = [attach.get(key_of(c["cord_id"])) for c in cords]
    if reading == "A":
        known = [p for p in pos if p is not None]
        if len(cords) > 1 and known and len(set(known)) == 1 and len(known) == len(cords):
            pos = [None] * len(cords)  # todas iguales: posición por defecto, no medida
    return pos


def segment(cords, pos):
    """Devuelve índices de corte (i = corte entre i-1 e i) o None si falta > 20 %."""
    n = len(cords)
    if n == 0 or sum(p is None for p in pos) / n > MAX_MISSING:
        return None
    gaps = {}
    for i in range(1, n):
        if pos[i] is not None and pos[i - 1] is not None:
            gaps[i] = pos[i] - pos[i - 1]
    if not gaps:
        return []
    med = statistics.median(gaps.values())
    fam = [colors.family(c["color"]) for c in cords]
    cuts = []
    for i, g in gaps.items():
        if g > med + GAP_CM or (fam[i] != fam[i - 1] and g > med):
            cuts.append(i)
    return sorted(cuts)


def regroup(cords, cuts):
    cs, gid = set(cuts), 0
    out = []
    for i, c in enumerate(cords):
        if i in cs:
            gid += 1
        out.append(dict(c, group=f"h06:{gid}"))
    return out


def recorded_cuts(cords):
    return [i for i in range(1, len(cords)) if cords[i]["group"] != cords[i - 1]["group"]]


def pval(cords, obs, reps):
    rng = random.Random(SEED)
    ok = hits = 0
    for _ in range(reps):
        b, _, _ = signature.best_match(null.shuffled(cords, rng))
        if b:
            ok += 1
            hits += b["score"] >= obs
    if ok < MIN_EVAL_REPS:
        return None, ok
    return (1 + hits) / (1 + ok), ok


def top10_threshold():
    path = os.path.join(ROOT, "results", "ranking.csv")
    with open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["puntaje_firma"]]
    scores = sorted((float(r["puntaje_firma"]) for r in rows), reverse=True)
    return scores[9] if len(scores) >= 10 else 0.0


def run(records, attach, reading, reps):
    print(f"\n=== Lectura {reading} ===")
    small = {k: r for k, r in records.items() if len(signature.groups_of(r["cords"])) < 6}
    big = {k: r for k, r in records.items() if len(signature.groups_of(r["cords"])) >= 6}
    st = Counter()
    gained, evaluable = [], []
    for k, r in small.items():
        cords = r["cords"]
        cuts = segment(cords, positions(cords, attach, reading))
        if cuts is None:
            st["sin evaluar: ATTACH_POS falta en > 20 %"] += 1
            continue
        ng = len(cuts) + 1
        if ng < 6:
            st["sigue con < 6 grupos"] += 1
            continue
        gained.append(k)
        new = regroup(cords, cuts)
        b, ok, inc = signature.best_match(new)
        if not b:
            st[">= 6 grupos pero sin ventana completa"] += 1
            continue
        evaluable.append((k, new, b))
    print(f"registros con < 6 grupos registrados: {len(small)}")
    for s, v in st.most_common():
        print(f"  {s}: {v}")
    print(f"ganan >= 6 grupos: {len(gained)} · evaluables con la firma: {len(evaluable)}")

    res = []
    for k, new, b in evaluable:
        p, ok = pval(new, b["score"], reps)
        res.append({"k": k, "kh": records[k]["kh"], "score": b["score"], "p": p, "ok": ok})
    tested = [x for x in res if x["p"] is not None]
    if tested:
        for x, q in zip(tested, null.bh([x["p"] for x in tested])):
            x["q"] = q
    th10 = top10_threshold()
    val = [x for x in tested if x["p"] < 0.05]
    print(f"con p (>= {MIN_EVAL_REPS} mezclas evaluables): {len(tested)} · mezclas insuficientes: "
          f"{len(res) - len(tested)} · p < 0,05: {len(val)} · q < 0,1: {sum(x.get('q', 1) < 0.1 for x in tested)}")
    print(f"umbral del top 10 en results/ranking.csv (puntaje): {th10:.4f}")
    for x in sorted(res, key=lambda x: -x["score"]):
        flag = " <- entraría al top 10 por puntaje" if x["score"] >= th10 else ""
        pq = f"p={x['p']:.3f} q={x.get('q', float('nan')):.3f}" if x["p"] is not None else f"mezclas evaluables {x['ok']}"
        print(f"  {x['kh']} {x['k']}: puntaje {x['score']:.4f} {pq}{flag}")

    # Control de la regla en registros con >= 6 grupos registrados
    tp = fp = fn = 0
    n_ctrl = n_skip = 0
    for k, r in big.items():
        cords = r["cords"]
        cuts = segment(cords, positions(cords, attach, reading))
        if cuts is None:
            n_skip += 1
            continue
        n_ctrl += 1
        rec = set(recorded_cuts(cords))
        got = set(cuts)
        tp += len(rec & got)
        fp += len(got - rec)
        fn += len(rec - got)
    prec = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    fmt = lambda v: "indefinida" if v is None else f"{v:.3f}"
    print(f"control (>= 6 grupos registrados: {len(big)}): comparables {n_ctrl}, sin evaluar {n_skip}; "
          f"cortes registrados {tp + fn}, cortes de la regla {tp + fp}, coinciden {tp}; "
          f"precisión {fmt(prec)}, exhaustividad {fmt(recall)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=500)
    a = ap.parse_args()
    records, _ = load.load(os.path.join(a.data, "medium", "quipus.sqlite"))
    attach, stats = load_attach(a.data)
    print(f"{len(records)} registros (filtros v2)")
    print(f"ATTACH_POS de nivel 1 en Large: {stats}")
    allc = [c for r in records.values() for c in r["cords"]]
    found = [attach[key_of(c['cord_id'])] for c in allc if key_of(c["cord_id"]) in attach]
    cnt = Counter("sin fila en Large" if key_of(c["cord_id"]) not in attach else
                  ("vacío" if attach[key_of(c["cord_id"])] is None else
                   ("0" if attach[key_of(c["cord_id"])] == 0 else "> 0")) for c in allc)
    print(f"colgantes de nivel 1 del análisis: {len(allc)} · ATTACH_POS {dict(cnt)} · "
          f"valores distintos de 0: {sorted(set(v for v in found if v))}")
    for reading in ("A", "B"):
        run(records, attach, reading, a.reps)


if __name__ == "__main__":
    main()
