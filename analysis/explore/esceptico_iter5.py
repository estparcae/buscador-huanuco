"""Escéptico · iteración 5: H33 (nulo que conserva corridas de valores iguales) y ataques a los finalistas.

Solución probada: v2 tal cual (quipu/ + run.py): sin no colgantes, sin grupo 0, p condicional
(solo mezclas evaluables, mínimo 20).

Criterios declarados ANTES de correr (iter 5, 04:15 Lima):

Tarea 1 · H33. Nulo «por corridas»: en cada registro, cada corrida máxima de cuerdas contiguas de
  nivel 1 con el MISMO valor (no vacío; incluye 0) y dentro del MISMO grupo es un bloque; las demás
  cuerdas son bloques de uno. Se barajan los bloques dentro del registro (el orden interno de cada
  bloque y las subsidiarias de cada cuerda viajan juntos) y se vuelcan en las posiciones fijas del
  registro (grupo y espaciado quedan, como quipu.null.shuffled). 500 réplicas, semilla 1549.
  M3 y M5 son los de explore/h08_motivos.py (sin cambios). p = (1 + #réplicas con conteo >= real)/501.
  Sobrevive si p < 0,01 (Bonferroni por los 5 motivos de F15).
  Sensibilidades (declaradas, no cambian el veredicto principal):
   (s1) corridas definidas en todo el registro (también cruzando el borde de grupo);
   (s2) solo para M3: valores y orden reales intactos; se barajan solo las listas de subsidiarias
        entre las cuerdas de nivel 1 del registro (¿las subsidiarias pequeñas caen en los pares
        iguales más que al azar, dados los pares?).
  Control: se informa cuántos registros tienen un par contiguo igual > 0 bajo cada nulo (el nulo
  debe acercarse a los 378 reales; las mezclas simples daban 334,9).

Tarea 2 · Finalistas KH0494, KH0008, KH0480, KH0131 sobre el puntaje de la firma (signature):
  (a) mezcla de grupos enteros (explore/esceptico_iter1.group_shuffle), 2.000 réplicas, semilla 1549;
  (b) nulo por corridas de la Tarea 1, 2.000 réplicas, semilla 1549.
  p condicional con >= 20 réplicas evaluables. Mantiene si p < 0,05 en ambos.

Tarea 3 · Dejar una cuerda fuera (KH0494, KH0008): para cada cuerda de nivel 1 de la ventana ganadora
  (span de la mejor ventana), su valor pasa a None (vacío); se recalcula el mejor puntaje y la p
  condicional con 500 mezclas (quipu.null.shuffled, semilla 1549). Se informa la fracción de cuerdas
  con las que el registro sigue validado (p < 0,05) y la caída máxima de puntaje. Frágil si alguna
  cuerda sola le quita la validación. Un registro que queda sin ventana evaluable cuenta como «no
  validado». Añadido tras ver que con el vacío KH0494 queda sin ventana evaluable (no declarado antes):
  variante «cuerda quitada» (la cuerda se elimina; el grupo pierde una cuerda y su valor).

Uso (desde la raíz del repo): python3 explore/esceptico_iter5.py --data <corpus open-quipu/quipus>
Solo librería estándar.
"""
import argparse
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from quipu import load, null, signature  # noqa: E402
from h08_motivos import motifs  # noqa: E402
from esceptico_iter1 import group_shuffle, relabel  # noqa: E402

SEED = 1549
REPS_MOTIF, REPS_FIN, REPS_LOO = 500, 2000, 500
MIN_EV, ALPHA, BONF = 20, 0.05, 0.01
FINALISTS = ["KH0494", "KH0008", "KH0480", "KH0131"]
LOO = ["KH0494", "KH0008"]


# ---------------------------------------------------------------- nulo por corridas
def run_blocks(cords, within_group=True):
    blocks = []
    for i, c in enumerate(cords):
        prev = cords[i - 1] if i else None
        same = (prev is not None and c["value"] is not None and c["value"] == prev["value"]
                and (not within_group or c["group"] == prev["group"]))
        if same:
            blocks[-1].append(i)
        else:
            blocks.append([i])
    return blocks


def place(cords, idx):
    out = []
    for pos, j in zip(cords, idx):
        s = cords[j]
        d = dict(pos)
        d.update(value=s["value"], color=s["color"], subs=s["subs"], orig_order=s["order"],
                 cord_id=s["cord_id"])
        out.append(d)
    return out


def block_shuffled(cords, blocks, rng):
    b = blocks[:]
    rng.shuffle(b)
    return place(cords, [i for blk in b for i in blk])


def subs_shuffled(cords, rng):
    subs = [c["subs"] for c in cords]
    rng.shuffle(subs)
    out = []
    for c, s in zip(cords, subs):
        d = dict(c)
        d["subs"] = s
        out.append(d)
    return out


def has_eq_pair(cs):
    v = [c["value"] for c in cs]
    return any(a is not None and a == b and a > 0 for a, b in zip(v, v[1:]))


# ---------------------------------------------------------------- puntaje
def score(cords):
    b = signature.best_match(cords)[0]
    return None if b is None else b["score"]


def pcond(obs, reps):
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def fmt(p, d=4):
    return "—" if p is None else f"{p:.{d}f}"


# ---------------------------------------------------------------- tarea 1
def task1(records, keys):
    print("\n=== Tarea 1 · H33: M3 y M5 frente al nulo que conserva corridas de valores iguales ===")
    real = {k: motifs(records[k]["cords"])[0] for k in keys}
    rc = {m: sum(m in real[k] for k in keys) for m in ("M3", "M5")}
    eq_real = sum(has_eq_pair(records[k]["cords"]) for k in keys)
    blk_g = {k: run_blocks(records[k]["cords"], True) for k in keys}
    blk_r = {k: run_blocks(records[k]["cords"], False) for k in keys}
    nb = sum(len(b) for b in blk_g.values())
    nrun = sum(sum(len(x) > 1 for x in b) for b in blk_g.values())
    print(f"registros {len(keys)} · bloques (por grupo) {nb}, de ellos corridas >= 2: {nrun}")

    variants = [("corridas por grupo (principal)", lambda k, rng: block_shuffled(records[k]["cords"], blk_g[k], rng)),
                ("(s1) corridas en todo el registro", lambda k, rng: block_shuffled(records[k]["cords"], blk_r[k], rng)),
                ("mezcla simple (F15, referencia)", lambda k, rng: null.shuffled(records[k]["cords"], rng)),
                ("(s2) solo subsidiarias (solo M3)", lambda k, rng: subs_shuffled(records[k]["cords"], rng))]
    res = {}
    for name, fn in variants:
        t = time.time()
        rng = random.Random(SEED)
        cnt = {"M3": [], "M5": [], "eq": []}
        for _ in range(REPS_MOTIF):
            c3 = c5 = ce = 0
            for k in keys:
                cs = fn(k, rng)
                p = motifs(cs)[0]
                c3 += "M3" in p
                c5 += "M5" in p
                ce += has_eq_pair(cs)
            cnt["M3"].append(c3)
            cnt["M5"].append(c5)
            cnt["eq"].append(ce)
        res[name] = cnt
        print(f"  [{name}] {time.time() - t:.0f} s")
    print(f"\nNulo | registros con par igual >0 (real {eq_real}) | M3 real {rc['M3']}: media nula, p | "
          f"M5 real {rc['M5']}: media nula, p")
    verdict = {}
    for name, cnt in res.items():
        row = [f"{sum(cnt['eq']) / REPS_MOTIF:.1f}"]
        for m in ("M3", "M5"):
            if name.startswith("(s2)") and m == "M5":
                row.append("— (sin cambio de valores)")
                continue
            mean = sum(cnt[m]) / REPS_MOTIF
            p = (1 + sum(x >= rc[m] for x in cnt[m])) / (1 + REPS_MOTIF)
            row.append(f"{mean:.1f}, p {p:.4f} ({'pasa' if p < BONF else 'no pasa'} 0,01)")
            verdict[(name, m)] = p
        print(f"{name} | " + " | ".join(row))
    return verdict


# ---------------------------------------------------------------- tarea 2
def task2(records, by_kh):
    print("\n=== Tarea 2 · Finalistas: mezcla de grupos enteros y nulo por corridas (2.000, semilla 1549) ===")
    print("KH | puntaje | grupos enteros p [evaluables] | por corridas p [evaluables] | mantiene p<0,05")
    for h in FINALISTS:
        k = by_kh[h]
        cords = records[k]["cords"]
        obs = score(cords)
        obs_g = score(relabel(cords))
        assert abs(obs - obs_g) < 1e-12
        rng = random.Random(SEED)
        rg = [score(group_shuffle(cords, rng)) for _ in range(REPS_FIN)]
        pg, ng = pcond(obs, rg)
        blocks = run_blocks(cords, True)
        rng = random.Random(SEED)
        rb = [score(block_shuffled(cords, blocks, rng)) for _ in range(REPS_FIN)]
        pb, nb_ = pcond(obs, rb)
        ok = pg is not None and pb is not None and pg < ALPHA and pb < ALPHA
        print(f"{h} | {obs:.4f} | {fmt(pg)} [{ng}] | {fmt(pb)} [{nb_}] | {'SÍ' if ok else 'NO'}"
              f"   (corridas >=2 en el registro: {sum(len(b) > 1 for b in blocks)} de {len(blocks)} bloques)")
        if pg is not None and pg > 0.02:
            alt = []
            for sd in (7, 2026):
                rng = random.Random(sd)
                alt.append(f"semilla {sd}: {fmt(pcond(obs, [score(group_shuffle(cords, rng)) for _ in range(REPS_FIN)])[0])}")
            print(f"      (post hoc, grupos enteros cerca del umbral) " + " · ".join(alt))


# ---------------------------------------------------------------- tarea 3
def task3(records, by_kh):
    print("\n=== Tarea 3 · Dejar una cuerda fuera (valor -> vacío), 500 mezclas, semilla 1549 ===")
    for h in LOO:
        k = by_kh[h]
        cords = records[k]["cords"]
        best = signature.best_match(cords)[0]
        lo, hi = best["span"]
        obs = best["score"]
        rng = random.Random(SEED)
        p0, n0 = pcond(obs, [score(null.shuffled(cords, rng)) for _ in range(REPS_LOO)])
        print(f"{h}: puntaje {obs:.4f}, p base {fmt(p0)} [{n0}], ventana cuerdas {lo}..{hi} "
              f"({hi - lo + 1} cuerdas, disposición {best['layout']})")
        for mode in ("vacío (None)", "cuerda quitada"):
            rows = []
            for i in range(lo, hi + 1):
                if cords[i]["value"] is None:
                    continue
                if mode.startswith("vacío"):
                    cs = [dict(c) for c in cords]
                    cs[i]["value"] = None
                else:
                    cs = cords[:i] + cords[i + 1:]
                s = score(cs)
                if s is None:
                    p, n = None, 0
                else:
                    rng = random.Random(SEED)
                    p, n = pcond(s, [score(null.shuffled(cs, rng)) for _ in range(REPS_LOO)])
                rows.append((i, cords[i]["order"], cords[i]["value"], s, p, n))
            valid = [r for r in rows if r[4] is not None and r[4] < ALPHA]
            unev = sum(r[3] is None for r in rows)
            print(f"  [{mode}] sigue validado en {len(valid)}/{len(rows)} ({100 * len(valid) / len(rows):.0f} %); "
                  f"no evaluable {unev}")
            drops = [(obs - r[3], r) for r in rows if r[3] is not None]
            if drops:
                md, mr = max(drops)
                print(f"    caída máxima de puntaje {md:.4f} (pos {mr[0]}, orden {mr[1]}, valor {mr[2]}: "
                      f"{mr[3]:.4f}, p {fmt(mr[4])}); caída media {sum(d for d, _ in drops) / len(drops):.4f}")
                ps = [r[4] for r in rows if r[4] is not None]
                if ps:
                    print(f"    p máx {max(ps):.4f} · p mediana {sorted(ps)[len(ps) // 2]:.4f}")
            for r in rows:
                if r[3] is not None and (r[4] is None or r[4] >= ALPHA):
                    print(f"    pierde: pos {r[0]} orden {r[1]} valor {r[2]} -> puntaje {fmt(r[3])}, "
                          f"p {fmt(r[4])} [{r[5]}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--only", default="123")
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    keys = sorted(records)
    by_kh = {r["kh"]: k for k, r in records.items() if r["kh"]}
    if "1" in args.only:
        task1(records, keys)
    if "2" in args.only:
        task2(records, by_kh)
    if "3" in args.only:
        task3(records, by_kh)
    print(f"\ntiempo total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
