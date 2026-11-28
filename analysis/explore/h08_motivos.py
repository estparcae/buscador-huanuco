"""H08 / H09 / H10 · Motivos propios de Huánuco en todo el corpus.

Criterio (declarado en STATE.md, iter 4, 03:08), sobre los 584 registros de la carga v2
(quipu.load.load por defecto: sin no colgantes, sin grupo 0). Cinco motivos binarios:
  M1 cierres gemelos: dos grupos de UNA cuerda con el mismo valor > 0, separados por
     <= 3 grupos (índices de grupo i < j con j - i <= 4);
  M2 = M1 con al menos una de las dos cuerdas de color mezclado (colors.is_mixed);
  M3 subsidiaria pequeña (valor no vacío, <= 20 % del valor del padre) en CADA miembro de
     un par contiguo de cuerdas de nivel 1 con el mismo valor (> 0);
  M4 serie de >= 3 cuerdas contiguas con el mismo patrón de color dentro de un grupo;
  M5 alternancia a, b, a, b de valores en cuerdas contiguas (a != b, sin vacíos).
Un vacío (None) nunca es igual a nada. Contiguo = orden del registro (recorded_order).
Nulo: 500 mezclas dentro de cada registro (quipu.null.shuffled, semilla 1549: valor, color y
subsidiarias viajan juntas; grupos y posiciones quedan). Por motivo: prevalencia real
(# registros) frente a la media mezclada; p = (1 + #réplicas con conteo >= real) / 501.
Bonferroni por 5 motivos: 0,01. Específico de Huánuco: # registros con M1 y M3 y M5,
real frente a mezclas, p < 0,05.
Exploratorio: conjunto A (Puruchuco/Huaquerones, Incahuasi, Santa) frente al resto, Fisher.

Uso: python3 explore/h08_motivos.py --data <corpus>
"""
import argparse
import math
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from quipu import colors, huanuco, load, null, signature  # noqa: E402

REPS, SEED = 500, 1549
MOTIFS = ["M1", "M2", "M3", "M4", "M5"]
BONF = 0.05 / len(MOTIFS)


def kh_range(a, b):
    return {f"KH{i:04d}" for i in range(a, b + 1)}


ROBUST = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321"]
SETS_A = {
    "Puruchuco/Huaquerones": kh_range(297, 319) | {"KH0404"},
    "Incahuasi": kh_range(491, 519),
    "Santa": kh_range(323, 328),
}
ALL_A = set().union(*SETS_A.values())


def motifs(cords):
    """Devuelve (set de motivos presentes, set de motivos evaluables)."""
    present, able = set(), set()
    n = len(cords)
    vals = [c["value"] for c in cords]
    cols = [c["color"] or "" for c in cords]
    groups = signature.groups_of(cords)

    # M1 / M2
    singles = [(gi, g["cords"][0]) for gi, g in enumerate(groups) if g["n"] == 1]
    for a in range(len(singles)):
        for b in range(a + 1, len(singles)):
            (gi, ca), (gj, cb) = singles[a], singles[b]
            if gj - gi > 4:
                break
            va, vb = ca["value"], cb["value"]
            if va is None or vb is None:
                continue
            able.update(("M1", "M2"))
            if va == vb and va > 0:
                present.add("M1")
                if colors.is_mixed(ca["color"]) or colors.is_mixed(cb["color"]):
                    present.add("M2")

    # M3
    def small_sub(c):
        p = c["value"]
        return any(s["value"] is not None and s["value"] <= 0.2 * p for s in c["subs"])

    for i in range(n - 1):
        a, b = vals[i], vals[i + 1]
        if a is None or b is None:
            continue
        able.add("M3")
        if a == b and a > 0 and small_sub(cords[i]) and small_sub(cords[i + 1]):
            present.add("M3")
            break

    # M4 (dentro de un grupo)
    for g in groups:
        gc = [c["color"] or "" for c in g["cords"]]
        if sum(bool(x) for x in gc) >= 3:
            able.add("M4")
        run = 1
        for k in range(1, len(gc)):
            run = run + 1 if gc[k] and gc[k] == gc[k - 1] else 1
            if run >= 3:
                present.add("M4")
                break
        if "M4" in present:
            break

    # M5
    for i in range(n - 3):
        w = vals[i:i + 4]
        if any(v is None for v in w):
            continue
        able.add("M5")
        if w[0] == w[2] and w[1] == w[3] and w[0] != w[1]:
            present.add("M5")
            break
    _ = cols
    return present, able


def co(p):
    return {"M1", "M3", "M5"} <= p


def fisher_greater(a, b, c, d):
    """Una cola (A > R): tabla [[a, b], [c, d]], a = A con motivo."""
    n1, n2, k = a + b, c + d, a + c
    N = n1 + n2

    def hyp(x):
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(N, k)
    return min(1.0, sum(hyp(x) for x in range(a, min(n1, k) + 1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    t0 = time.time()

    # Control de cordura: el modelo QU1001 tiene los cinco motivos
    hp, _ = motifs(huanuco.as_record()["cords"])
    print("Cordura QU1001:", sorted(hp), "OK" if set(MOTIFS) <= hp else "FALLA")

    records, nq = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    keys = sorted(records)
    print(f"Registros: {len(keys)} (quipus en la base: {nq})")

    real = {k: motifs(records[k]["cords"]) for k in keys}
    real_cnt = {m: sum(m in real[k][0] for k in keys) for m in MOTIFS}
    able_cnt = {m: sum(m in real[k][1] for k in keys) for m in MOTIFS}
    real_co = [k for k in keys if co(real[k][0])]

    rng = random.Random(SEED)
    rep_cnt = {m: [] for m in MOTIFS}
    rep_co = []
    for _ in range(REPS):
        cnt = dict.fromkeys(MOTIFS, 0)
        c3 = 0
        for k in keys:
            p, _ = motifs(null.shuffled(records[k]["cords"], rng))
            for m in p:
                cnt[m] += 1
            c3 += co(p)
        for m in MOTIFS:
            rep_cnt[m].append(cnt[m])
        rep_co.append(c3)

    print(f"\nMotivo | evaluables | no evaluables | real | media mezclas | p global | pasa Bonferroni ({BONF})")
    for m in MOTIFS:
        mean = sum(rep_cnt[m]) / REPS
        p = (1 + sum(x >= real_cnt[m] for x in rep_cnt[m])) / (1 + REPS)
        print(f"{m} | {able_cnt[m]} | {len(keys) - able_cnt[m]} | {real_cnt[m]} | {mean:.1f} | {p:.4f} | "
              f"{'sí' if p < BONF else 'no'}")
    mean_co = sum(rep_co) / REPS
    p_co = (1 + sum(x >= len(real_co) for x in rep_co)) / (1 + REPS)
    able_co = sum({"M1", "M3", "M5"} <= real[k][1] for k in keys)
    print(f"\nCo-ocurrencia M1+M3+M5: real {len(real_co)} | media mezclas {mean_co:.2f} | p {p_co:.4f} "
          f"| evaluable en los tres: {able_co}")
    print("Registros con la co-ocurrencia:", ", ".join(f"{records[k]['kh']}({k})" for k in real_co) or "ninguno")

    def kh(k):
        return records[k]["kh"]

    for m in ("M1", "M3", "M5"):
        print(f"Registros con {m}:", ", ".join(kh(k) or k for k in keys if m in real[k][0]))

    # Contexto (no declarado): ¿el exceso de M3 y M5 es propio o viene de valores repetidos?
    def has_eq_pair(cs):
        v = [c["value"] for c in cs]
        return any(a is not None and a == b and a > 0 for a, b in zip(v, v[1:]))
    rng2 = random.Random(SEED + 1)
    eq_real = sum(has_eq_pair(records[k]["cords"]) for k in keys)
    eq_rep = [sum(has_eq_pair(null.shuffled(records[k]["cords"], rng2)) for k in keys) for _ in range(100)]
    print(f"Contexto: registros con un par contiguo igual > 0: real {eq_real} vs mezclas {sum(eq_rep)/100:.1f}")

    by_kh = {kh(k): k for k in keys if kh(k)}
    print("\nCandidatos robustos:")
    for h in ROBUST:
        k = by_kh.get(h)
        print(f"  {h}: " + ("no está" if k is None else
                            f"motivos {sorted(real[k][0]) or '-'} · evaluables {sorted(real[k][1])}"))

    print("\nControl positivo (registros con algún motivo):")
    for name, s in SETS_A.items():
        ks = [by_kh[h] for h in sorted(s) if h in by_kh]
        print(f"  {name}: {len(ks)} registros")
        for m in MOTIFS:
            hits = [kh(k) for k in ks if m in real[k][0]]
            print(f"    {m} ({len(hits)}): {', '.join(hits) or '-'}")
        print(f"    M1+M3+M5: {', '.join(kh(k) for k in ks if co(real[k][0])) or '-'}")

    print("\nExploratorio A vs resto (Fisher una cola A > R; también entre evaluables):")
    inA = [k for k in keys if kh(k) in ALL_A]
    inR = [k for k in keys if kh(k) not in ALL_A]
    for m in MOTIFS:
        a = sum(m in real[k][0] for k in inA)
        c = sum(m in real[k][0] for k in inR)
        pa = fisher_greater(a, len(inA) - a, c, len(inR) - c)
        eA = [k for k in inA if m in real[k][1]]
        eR = [k for k in inR if m in real[k][1]]
        ae = sum(m in real[k][0] for k in eA)
        ce = sum(m in real[k][0] for k in eR)
        pe = fisher_greater(ae, len(eA) - ae, ce, len(eR) - ce)
        print(f"  {m}: A {a}/{len(inA)} vs R {c}/{len(inR)} (p {pa:.3f}) · evaluables A {ae}/{len(eA)} "
              f"vs R {ce}/{len(eR)} (p {pe:.3f})")
    print(f"\nTiempo: {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
