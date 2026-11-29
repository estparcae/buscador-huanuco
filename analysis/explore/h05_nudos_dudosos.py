"""H05 · Lecturas de nudos dudosas en el top 6 de robustez (F14).

Candidatos: KH0494, KH0008, KH0480, KH0131, KH0408, KH0321 (solución v2: sin no colgantes,
sin grupo 0, vacío = None).

Criterio declarado ANTES de puntuar (iter 4, 03:10). Una cuerda (colgante de nivel 1 o
subsidiaria) es DUDOSA si cumple al menos una de estas condiciones (Large: okr_knot /
as1_as9_knot según el origen de la cuerda, accepted_knot, Medium: cord.value_status):
  estado     value_status distinto de available (ya es vacío en v2: se cuenta, no cambia nada)
  rechazado  tiene nudos en la tabla de nudos que no están en accepted_knot (curación los quitó)
  ajustado   total_value no es la suma de knot_value_type de sus nudos aceptados, o un nudo
             aceptado no aparece en la tabla de nudos
  L1         nudo largo (L) aceptado con NUM_TURNS = 1 (se confunde con un simple)
  ocho       nudo en ocho (E) o doble ocho (EE) aceptado
  tipo_raro  nudo aceptado con TYPE_CODE vacío, '' u otro tipo poco común (SP, TF, LL, BL)
Escenarios:
  estricto   todas las dudosas pasan a None (resultado principal de H05, como pide la hipótesis)
  sin_ochos  igual pero sin la condición «ocho» sola (el ocho es la forma normal de escribir 1 en
             las unidades según la convención de Ascher/OKR; sensibilidad)
Con cada escenario: mejor ventana de nuevo (quipu.signature.best_match) y p condicional con 500
mezclas (quipu.null.shuffled), semilla 1549, mínimo 20 mezclas evaluables. Sobrevive si p < 0,05.
Se informa además si la ventana original sigue siendo evaluable y su puntaje.
Un vacío no es cero: las cuerdas dudosas quedan vacías, nunca en 0.

Uso (desde la raíz del repo): python3 explore/h05_nudos_dudosos.py --data <corpus open-quipu/quipus>
Solo librería estándar.
"""
import argparse
import csv
import os
import random
import sqlite3
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from quipu import load, null, signature  # noqa: E402

TOP6 = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321"]
REPS, SEED, MIN_EV = 500, 1549, 20
RARE = {"", "''", "SP", "TF", "LL", "BL"}
FLAGS = ["estado", "rechazado", "ajustado", "L1", "ocho", "tipo_raro"]


def read_csv(path, qids):
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["quipu_id"] in qids:
                yield r


def kid(x):
    return str(int(float(x)))


def knot_tables(data, qids):
    base = os.path.join(data, "large", "csv")
    knots = defaultdict(list)
    for fname, prefix in (("okr_knot.csv", "okr"), ("as1_as9_knot.csv", "as1_as9")):
        for r in read_csv(os.path.join(base, fname), qids):
            knots[f"{prefix}:cord:{r['CORD_ID']}"].append(r)
    acc = defaultdict(set)
    for r in read_csv(os.path.join(base, "accepted_knot.csv"), qids):
        acc[r["cord_id"]].add(kid(r["okr_knot_id"]))
    return knots, acc


def flags_for(cid, total, status, knots, acc):
    f = set()
    if status != "available":
        f.add("estado")
    ks = knots.get(cid, [])
    ids = {kid(k["KNOT_ID"]) for k in ks}
    a = acc.get(cid, set())
    if ids - a:
        f.add("rechazado")
    accepted = [k for k in ks if kid(k["KNOT_ID"]) in a]
    if a - ids:
        f.add("ajustado")
    if status == "available":
        s = sum(int(float(k["knot_value_type"] or 0)) for k in accepted)
        if s != total:
            f.add("ajustado")
    for k in accepted:
        t = k["TYPE_CODE"].strip()
        if t == "L" and float(k["NUM_TURNS"] or 0) == 1:
            f.add("L1")
        if t in ("E", "EE"):
            f.add("ocho")
        if t in RARE:
            f.add("tipo_raro")
    return f


def score(cords):
    return (signature.best_match(cords)[0] or {}).get("score")


def pcond(cords):
    obs = score(cords)
    if obs is None:
        return None, None, 0
    rng = random.Random(SEED)
    v = [s for s in (score(null.shuffled(cords, rng)) for _ in range(REPS)) if s is not None]
    if len(v) < MIN_EV:
        return obs, None, len(v)
    return obs, (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def emptied(cords, bad):
    out = []
    for c in cords:
        d = dict(c)
        d["subs"] = [dict(s, value=None) if s["cord_id"] in bad else s for s in c["subs"]]
        if c["cord_id"] in bad:
            d["value"] = None
        out.append(d)
    return out


def fixed_window(cords, b):
    groups = signature.groups_of(cords)
    r = signature.score_window(cords, groups, b["layout"], b["assign"], b["others"])
    return None if r is None else r["score"]


def fmt_p(p):
    return "sin p" if p is None else f"{p:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    db = os.path.join(a.data, "medium", "quipus.sqlite")
    records, _ = load.load(db)
    byk = {r["kh"]: r for r in records.values()}
    qids = {byk[k]["quipu_id"] for k in TOP6}
    knots, acc = knot_tables(a.data, qids)
    con = sqlite3.connect(db)
    info = {cid: (tv, vs) for cid, tv, vs in con.execute(
        "select cord_id, total_value, value_status from cord where quipu_id in (%s)" % ",".join("?" * len(qids)),
        sorted(qids))}

    summary = []
    for kh in TOP6:
        rec = byk[kh]
        cords = rec["cords"]
        fl = {}
        for c in cords:
            for x in [c] + c["subs"]:
                tv, vs = info[x["cord_id"]]
                fl[x["cord_id"]] = flags_for(x["cord_id"], tv, vs, knots, acc)
        b, _, _ = signature.best_match(cords)
        lo, hi = b["span"]
        win_ids = {c["cord_id"] for c in cords[lo:hi + 1]}
        lvl1 = [c["cord_id"] for c in cords]
        print(f"\n== {kh} ({rec['quipu_id']}): {len(cords)} colgantes; ventana original {b['layout']} "
              f"cuerdas {lo}-{hi} ({hi - lo + 1}), puntaje {b['score']:.4f}")
        cnt_rec = Counter(f for cid in lvl1 for f in fl[cid])
        cnt_win = Counter(f for cid in win_ids for f in fl[cid])
        subs_flag = sum(1 for c in cords for s in c["subs"] if fl[s["cord_id"]] - {"estado"})
        print("   colgantes por condición (registro / ventana): " +
              ", ".join(f"{f} {cnt_rec[f]}/{cnt_win[f]}" for f in FLAGS) +
              f"; subsidiarias dudosas {subs_flag}")
        det = [(c["order"], c["value"], sorted(fl[c["cord_id"]])) for c in cords[lo:hi + 1]
               if fl[c["cord_id"]] - {"estado"}]
        if det:
            print("   en la ventana (orden, valor, condiciones):", det)
        row = {"kh": kh, "base": b["score"]}
        for scen, drop in (("estricto", set()), ("sin_ochos", {"ocho"})):
            bad = {cid for cid, f in fl.items() if (f - {"estado"}) - drop}
            new1 = [cid for cid in lvl1 if cid in bad and info[cid][1] == "available"]
            new_win = [cid for cid in new1 if cid in win_ids]
            cc = emptied(cords, bad)
            fw = fixed_window(cc, b)
            nb, ok, inc = signature.best_match(cc)
            obs, p, nev = pcond(cc)
            same = nb is not None and nb["span"] == b["span"] and nb["assign"] == b["assign"]
            best_txt = "ninguna" if nb is None else f"{obs:.4f} ({nb['layout']} {nb['span']}, misma: {same})"
            print(f"   [{scen}] colgantes vaciados: {len(new1)} en el registro, {len(new_win)} en la ventana; "
                  f"ventana original {'no evaluable' if fw is None else f'{fw:.4f}'}; "
                  f"mejor ventana {best_txt}; "
                  f"evaluadas {ok}, incompletas {inc}; p {fmt_p(p)} ({nev} mezclas evaluables)")
            row[scen] = (len(new1), len(new_win), obs, p, nev)
        summary.append(row)

    print("\n== Resumen (sobrevive = p < 0,05)")
    print("| KH | puntaje v2 | estricto: vaciadas reg/vent | puntaje | p | sobrevive | sin_ochos: vaciadas reg/vent | puntaje | p | sobrevive |")
    for r in summary:
        cells = [r["kh"], f"{r['base']:.3f}"]
        for scen in ("estricto", "sin_ochos"):
            n1, nw, obs, p, nev = r[scen]
            surv = "no evaluable" if obs is None else ("sin p" if p is None else ("sí" if p < 0.05 else "no"))
            cells += [f"{n1}/{nw}", "—" if obs is None else f"{obs:.3f}", fmt_p(p), surv]
        print("| " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
