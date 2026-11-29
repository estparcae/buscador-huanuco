"""H02 · Cuerdas que no son colgantes en el nivel 1.

Criterio (declarado antes, STATE.md iter 1 00:00): excluir del nivel 1 las cuerdas con
okr_classification T, TPA, M, K, PA, X, A, B, C, D, E, F; recalcular la firma
(quipu.signature.best_match) y la mezcla dentro del registro (quipu.null, 200 réplicas,
semilla 1549). El top 5 de la línea base «se mantiene» si al menos 4 de 5 siguen con
p < 0,05 y en el top 10 del ranking validado.

Además (insumo para H07, solo informe): para el top 10 de la línea base, valores de las
cuerdas superiores (T en nivel 1 y T en nivel -1, que load.py no carga) y si alguno es igual
a la suma de un grupo, de un tramo contiguo de grupos o de un bloque de la ventana elegida.

Uso: python3 explore/h02_sin_no_colgantes.py --data <corpus>/quipus [--reps 200]
"""
import argparse
import os
import sqlite3
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quipu import load, null, signature  # noqa: E402

EXCL = {"T", "TPA", "M", "K", "PA", "X", "A", "B", "C", "D", "E", "F"}
SEED = 1549


def score_fn(cords):
    return (signature.best_match(cords)[0] or {}).get("score")


def run(records, reps, label):
    real, status = {}, {}
    for k, r in records.items():
        b, ok, inc = signature.best_match(r["cords"])
        real[k] = b
        status[k] = "evaluado" if b else ("menos de 6 grupos" if ok + inc == 0 else "grupos con valores vacíos")
    ev = [k for k in records if real[k]]
    rp = null.replicate_scores({k: records[k] for k in ev}, score_fn, reps, seed=SEED)
    p = {}
    for k in ev:
        obs = real[k]["score"]
        p[k] = (1 + sum(1 for s in rp[k] if s is not None and s >= obs)) / (1 + reps)
    raw = sorted(ev, key=lambda k: (-real[k]["score"], p[k]))
    ranked = [k for k in raw if p[k] < 0.05] + [k for k in raw if p[k] >= 0.05]
    print(f"[{label}] registros {len(records)} · evaluables {len(ev)} · p<0,05: "
          f"{sum(p[k] < 0.05 for k in ev)} · no evaluados: {dict(Counter(s for s in status.values() if s != 'evaluado'))}")
    return real, status, p, ranked


def top_cords(db, records):
    """Cuerdas superiores por registro: T de nivel 1 (en records) y T de nivel -1 (fuera de load)."""
    con = sqlite3.connect(db)
    out = defaultdict(list)
    for qid, ri, order, v, vs, gid, lvl in con.execute(
            "select quipu_id, record_index, recorded_order, total_value, value_status, okr_group_id, okr_level "
            "from cord where okr_classification in ('T','TPA') and okr_level in (1,-1)"):
        out[f"{qid}#{ri}"].append({"order": order, "value": v if vs == "available" else None,
                                   "status": vs, "group": gid, "level": lvl})
    return out


def sums_in_window(b, self_order=None):
    """Sumas candidatas dentro de la ventana: cada grupo, cada tramo contiguo de grupos, bloques.
    Los tramos que contienen a la propia cuerda superior (self_order) no cuentan."""
    groups = b["groups"]
    idx = sorted(list(b["assign"].values()) + b["others"])
    lo, hi = idx[0], idx[-1]
    cand = {}
    for i in range(lo, hi + 1):
        acc = 0
        for j in range(i, hi + 1):
            s = groups[j]["sum"]
            if s is None or any(c["order"] == self_order for c in groups[j]["cords"]):
                break
            acc += s
            name = f"grupo[{i}]" if i == j else f"grupos[{i}..{j}]"
            cand.setdefault(acc, []).append(name)
    gi = [g for g in range(lo, hi + 1) if any(c["order"] == self_order for c in groups[g]["cords"])]
    if gi:
        return cand  # la cuerda forma parte de la ventana: los bloques la incluyen a ella misma
    cand.setdefault(b["estatal"], []).append("bloque estatal (1+2+6)")
    cand.setdefault(b["local"], []).append("bloque local (3+4+7)")
    cand.setdefault(b["estatal"] + b["local"], []).append("total de la ventana")
    return cand


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=200)
    a = ap.parse_args()
    db = os.path.join(a.data, "medium/quipus.sqlite")
    base_recs, _ = load.load(db)

    # Conteo de clases excluidas en nivel 1
    cls = Counter()
    recs_with = set()
    for k, r in base_recs.items():
        for c in r["cords"]:
            if c["classification"] in EXCL:
                cls[c["classification"]] += 1
                recs_with.add(k)
    other = Counter(c["classification"] for r in base_recs.values() for c in r["cords"]
                    if c["classification"] and c["classification"] not in EXCL)
    print(f"cuerdas de nivel 1 excluidas: {sum(cls.values())} ({dict(cls.most_common())}) en {len(recs_with)} registros")
    print(f"clases de nivel 1 no listadas en el criterio (se conservan): {dict(other)}")

    filt = {}
    for k, r in base_recs.items():
        cs = [c for c in r["cords"] if c["classification"] not in EXCL]
        if cs:
            filt[k] = dict(r, cords=cs)
    print(f"registros que quedan sin cuerdas de nivel 1: {len(base_recs) - len(filt)}")

    b_real, b_status, b_p, b_rank = run(base_recs, a.reps, "línea base")
    f_real, f_status, f_p, f_rank = run(filt, a.reps, "sin no colgantes")
    kh = {k: r["kh"] for k, r in base_recs.items()}

    # Cambios de evaluabilidad
    gained = [k for k in filt if f_real[k] and not b_real[k]]
    lost = [k for k in base_recs if b_real[k] and not (k in filt and f_real[k])]
    print(f"\nevaluables: base {sum(1 for k in b_real if b_real[k])} -> filtrado {sum(1 for k in f_real if f_real[k])} "
          f"(+{len(gained)} {[kh[k] for k in gained]}, -{len(lost)} {[kh[k] for k in lost]})")
    ev_both = [k for k in base_recs if b_real[k] and k in filt and f_real[k]]
    changed = [k for k in ev_both if abs(b_real[k]["score"] - f_real[k]["score"]) > 1e-9]
    affected_ev = [k for k in ev_both if k in recs_with]
    print(f"evaluables en ambos con cuerdas excluidas: {len(affected_ev)}; con puntaje distinto: {len(changed)}")

    # Top 10 de la línea base: dónde están las cuerdas excluidas
    print("\nTop 10 línea base · cuerdas excluidas (posición en nivel 1, dentro/fuera de la ventana):")
    for i, k in enumerate(b_rank[:10], 1):
        b = b_real[k]
        lo, hi = b["span"]
        ex = [(j, c["classification"], c["order"]) for j, c in enumerate(base_recs[k]["cords"]) if c["classification"] in EXCL]
        inside = [e for e in ex if lo <= e[0] <= hi]
        print(f" {i:2d}. {kh[k]} ({k}) ventana idx {lo}-{hi}: {len(ex)} excluidas, {len(inside)} dentro"
              + (f" -> {[(c, o) for _, c, o in inside]}" if inside else "")
              + (f" · fuera: {dict(Counter(e[1] for e in ex if e not in inside))}" if len(ex) > len(inside) else ""))

    # Nuevo top 10
    print("\nNuevo top 10 (validado p<0,05 primero, por puntaje):")
    bpos = {k: i + 1 for i, k in enumerate(b_rank)}
    for i, k in enumerate(f_rank[:10], 1):
        f = f_real[k]
        print(f" {i:2d}. {kh[k]} ({k}) puntaje {f['score']:.4f} p={f_p[k]:.3f} · puesto base {bpos.get(k, '-')}")

    # Veredicto
    fpos = {k: i + 1 for i, k in enumerate(f_rank)}
    hold = 0
    print("\nTop 5 de la línea base tras el filtro:")
    for k in b_rank[:5]:
        if k in filt and f_real[k]:
            ok = f_p[k] < 0.05 and fpos[k] <= 10
            hold += ok
            print(f" {kh[k]}: base {b_real[k]['score']:.4f} p={b_p[k]:.3f} -> {f_real[k]['score']:.4f} "
                  f"p={f_p[k]:.3f} puesto {fpos[k]} {'MANTIENE' if ok else 'NO'}")
        else:
            print(f" {kh[k]}: no evaluable tras el filtro ({f_status.get(k, 'sin cuerdas')})")
    print(f"=> {hold} de 5 se mantienen; criterio (>=4): {'SE MANTIENE' if hold >= 4 else 'NO SE MANTIENE'}")

    # H07: cuerdas superiores del top 10 base
    print("\nCuerdas superiores (T/TPA, nivel 1 y nivel -1) en el top 10 base y sumas de la ventana:")
    tops = top_cords(db, base_recs)
    for i, k in enumerate(b_rank[:10], 1):
        t = tops.get(k, [])
        if not t:
            print(f" {kh[k]}: sin cuerdas superiores")
            continue
        b = b_real[k]
        lo, hi = b["span"]
        cords = base_recs[k]["cords"]
        o_lo, o_hi = cords[lo]["order"], cords[hi]["order"]
        print(f" {kh[k]}: {len(t)} cuerdas superiores; ventana en recorded_order {o_lo}-{o_hi}")
        for tc in sorted(t, key=lambda x: (x["order"] or 0)):
            cand = sums_in_window(b, tc["order"] if tc["level"] == 1 else None)
            hit = cand.get(tc["value"]) if tc["value"] is not None else None
            own = [r for r, g in b["assign"].items()
                   if tc["level"] == 1 and any(c["order"] == tc["order"] for c in b["groups"][g]["cords"])]
            near = o_lo <= (tc["order"] or -1) <= o_hi
            print(f"    orden {tc['order']} nivel {tc['level']} valor {tc['value'] if tc['value'] is not None else tc['status']}"
                  f" {'(dentro de la ventana)' if near else ''}"
                  + (f" [es el grupo {own[0]} del modelo]" if own else "") + " -> "
                  + (f"IGUAL a {hit}" if hit else "sin suma igual en la ventana"))
    print("(sumas sin contar el tramo que contiene a la propia cuerda superior; grupo[i] = índice de grupo del registro)")
    print(f"\nreplicas {a.reps}, semilla {SEED}")


if __name__ == "__main__":
    main()
