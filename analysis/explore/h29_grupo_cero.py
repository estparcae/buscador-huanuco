"""H29 · okr_group_id = 0: ¿cambia algo agrupar solo con okr_group_id > 0 (como pide la guía)?

Hoy quipu.signature.groups_of trata el 0 como un grupo más. Criterio (declarado antes, STATE.md
iter 2 01:08): contar cuerdas y registros de nivel 1 con grupo 0, y recalcular la firma de esos
registros con dos tratamientos:
  A (principal) «sin grupo»: las cuerdas con grupo 0 se sacan de la agrupación (no forman grupo ni
    cuentan en sumas; los grupos vecinos quedan contiguos).
  B (sensibilidad) «cada una su grupo»: cada cuerda con grupo 0 es un grupo de una cuerda.
Se hace sobre el nivel 1 completo (como run.py) y sin no colgantes (como F2). Si un registro
afectado pasa a ser evaluable o cambia su puntaje, se calcula su p con 200 mezclas dentro del
registro (quipu.null, semilla 1549). También se revisa si alguno está en el top 10 de
results/ranking.csv.

Uso: python3 explore/h29_grupo_cero.py --data <corpus>/quipus [--reps 200]
"""
import argparse
import csv
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quipu import load, null, signature  # noqa: E402

EXCL = {"T", "TPA", "M", "K", "PA", "X", "A", "B", "C", "D", "E", "F"}
SEED = 1549
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def treat(cords, mode):
    if mode == "actual":
        return list(cords)
    if mode == "A":
        return [c for c in cords if c["group"] != 0]
    out = []
    for i, c in enumerate(cords):
        out.append(dict(c, group=f"cero:{i}") if c["group"] == 0 else c)
    return out


def evaluate(cords):
    if not cords:
        return None, "sin cuerdas", 0
    b, ok, inc = signature.best_match(cords)
    st = "evaluado" if b else ("menos de 6 grupos" if ok + inc == 0 else "grupos con valores vacíos")
    return b, st, len(signature.groups_of(cords))


def pval(cords, obs, reps):
    rng = random.Random(SEED)
    hits = 0
    for _ in range(reps):
        b, _, _ = signature.best_match(null.shuffled(cords, rng))
        if b and b["score"] >= obs:
            hits += 1
    return (1 + hits) / (1 + reps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=200)
    a = ap.parse_args()
    recs, _ = load.load(os.path.join(a.data, "medium/quipus.sqlite"))

    z = {k: [c for c in r["cords"] if c["group"] == 0] for k, r in recs.items()}
    z = {k: v for k, v in z.items() if v}
    nz = sum(len(v) for v in z.values())
    print(f"cuerdas de nivel 1 con okr_group_id = 0: {nz} en {len(z)} registros "
          f"(de {sum(len(r['cords']) for r in recs.values())} cuerdas y {len(recs)} registros)")
    nulls = sum(1 for r in recs.values() for c in r["cords"] if c["group"] is None)
    print(f"cuerdas de nivel 1 con okr_group_id nulo: {nulls}")

    top = []
    path = os.path.join(ROOT, "results/ranking.csv")
    if os.path.exists(path):
        with open(path) as f:
            top = [row["kh"] for row in csv.DictReader(f)][:10]

    changes = 0
    for k in sorted(z):
        r = recs[k]
        cls = dict(Counter(c["classification"] or "-" for c in z[k]))
        pos = [i for i, c in enumerate(r["cords"]) if c["group"] == 0]
        vals = Counter("vacío" if c["value"] is None else "con valor" for c in z[k])
        print(f"\n{r['kh']} ({k}) · {len(r['cords'])} cuerdas de nivel 1 · grupo 0: {len(z[k])} "
              f"(posiciones {pos[0]}–{pos[-1]}, clases {cls}, {dict(vals)}) · "
              f"{'EN EL TOP 10' if r['kh'] in top else 'fuera del top 10'}")
        for variant, base in (("nivel 1 completo", r["cords"]),
                              ("sin no colgantes", [c for c in r["cords"] if c["classification"] not in EXCL])):
            res = {}
            for mode in ("actual", "A", "B"):
                res[mode] = evaluate(treat(base, mode))
            line = " · ".join(f"{m}: {res[m][2]} grupos, {res[m][1]}"
                              + (f" {res[m][0]['score']:.4f}" if res[m][0] else "") for m in res)
            print(f"   [{variant}] {line}")
            for mode in ("A", "B"):
                b0, b1 = res["actual"][0], res[mode][0]
                if (b0 is None) != (b1 is None) or (b0 and b1 and abs(b0["score"] - b1["score"]) > 1e-9):
                    changes += 1
                    cs = treat(base, mode)
                    if b1:
                        print(f"      cambio con {mode}: puntaje {b1['score']:.4f} p={pval(cs, b1['score'], a.reps):.3f}")
                    else:
                        print(f"      cambio con {mode}: deja de ser evaluable")
    print(f"\nregistros × variante × tratamiento con cambio de evaluabilidad o puntaje: {changes}")
    print(f"top 10 actual (results/ranking.csv): {top}")
    print(f"réplicas {a.reps}, semilla {SEED}")


if __name__ == "__main__":
    main()
