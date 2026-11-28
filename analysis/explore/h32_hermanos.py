"""H32 · Hermanos de sitio (Explorador A, iteración 5).

Pregunta: ¿el parecido con Huánuco de KH0494 (Incahuasi) y de KH0408 (Callango) aparece
también en los quipus de su mismo lote? Si aparece en todo el lote, es un rasgo del archivo
o del registrador; si solo en el candidato, es un rasgo del cordón.

Lotes (declarados antes de correr; alias -> KH con medium/quipus.csv):
  L1 Incahuasi, «Big pile» del Sector C (Unidad 19K, UE 2): UR255–UR261 = KH0491–KH0497,
     más los «match» de las notas de Large (okr_khipu_main.NOTES): UR267A = KH0503
     («UR255 'Match'») y UR267B = KH0504 («UR256 partial 'match'»).
  L2 Callango (AMNH): UR169 = KH0408 y UR187 = KH0425 («Ica Valley, near Callango»), más
     AS190–AS197 = KH0208–KH0215 (notas: «provenance is near Callengo, Ica Valley»).
  L2b (solo informativo, no entra en la clasificación): «Valle de Ica Hacienda Callango
     Ocucaje» del Museo Regional de Ica (UR139–UR162).

Por registro, con la solución v2 (quipu/ tal cual: sin no colgantes, sin grupo 0):
  evaluable   la firma tiene al menos una ventana completa (si no, el motivo: menos de 6
              grupos o grupos con valores vacíos).
  puntaje     mejor ventana de signature.best_match.
  p           condicional dentro del registro: 500 mezclas con random.Random(1549) propio de
              cada registro; solo cuentan las mezclas evaluables (mínimo 20).
              p = (1 + #mezclas >= real) / (1 + evaluables).
  p_esp       Huánuco frente a las 179 permutaciones distintas de sus 6 sumas de grupo
              (código de esceptico_iter3): p_esp = (1 + #controles >= Huánuco) / 180.
Clasificación por lote (criterio de STATE.md, H32):
  «rasgo de lote»     >= 50 % de los evaluables del lote (con p calculable) tienen p < 0,05.
  «rasgo del cordón»  solo el candidato del lote valida.
  Si el lote tiene un solo evaluable, el criterio no se puede decidir (se declara).
Pares «match» (UR255/UR267A y UR256/UR267B): alineamiento local de las secuencias de
valores de nivel 1 (Smith-Waterman: igual +2, distinto -1, hueco -1) y se mira si la mejor
ventana de un miembro cae sobre las cuerdas correspondientes del otro (solapamiento de
índices alineados, Jaccard) y qué puntaje tiene el otro en la ventana correspondiente.

Uso (desde la raíz del repo): python3 explore/h32_hermanos.py --data <open-quipu/quipus>
Solo librería estándar. No modifica quipu/, run.py, results/ ni viewer/.
"""
import argparse
import csv
import itertools
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from quipu import load, null, signature  # noqa: E402
from esceptico_iter3 import best_under, precompute  # noqa: E402

REPS = 500
SEED = 1549
MIN_EV = 20
ALPHA = 0.05
ROLES = signature.ROLES

LOTS = {
    "L1 Incahuasi (Big pile + match)": {
        "candidato": "UR258",
        "alias": ["UR255", "UR256", "UR257", "UR258", "UR259", "UR260", "UR261", "UR267A", "UR267B"],
    },
    "L2 Callango (AMNH)": {
        "candidato": "UR169",
        "alias": ["UR169", "UR187"] + [f"AS{i}" for i in range(190, 198)],
    },
}
INFO_LOT = ("L2b Hacienda Callango Ocucaje (Museo de Ica, informativo)",
            ["UR139", "UR140", "UR142", "UR143", "UR151", "UR154", "UR155", "UR162"])
PAIRS = [("UR255", "UR267A"), ("UR256", "UR267B")]
# base del corpus v2 (F10/F18): 13 validados de 90 registros con p calculable
BASE_RATE = 13 / 90


def alias_map(data):
    out = {}
    with open(os.path.join(data, "medium/quipus.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            out[r["alias"]] = (r["quipu_id"], json.loads(r["okr_ids"] or "[]"), r["provenance"])
    return out


def score(cords):
    return (signature.best_match(cords)[0] or {}).get("score")


def pcond(obs, cords):
    rng = random.Random(SEED)
    reps = [score(null.shuffled(cords, rng)) for _ in range(REPS)]
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def p_esp(cords, perms, hu):
    wins = precompute(cords)
    h = best_under(wins, hu)
    ge = sum(best_under(wins, dict(zip(ROLES, pp))) >= h - 1e-12 for pp in perms)
    return (1 + ge) / (1 + len(perms))


def status_of(cords):
    b, ok, inc = signature.best_match(cords)
    ng = len(signature.groups_of(cords))
    if b:
        return b, "evaluable", ng
    return None, ("menos de 6 grupos" if ok + inc == 0 else "grupos con valores vacíos"), ng


def sw_align(a, b):
    """Smith-Waterman sobre valores (None nunca coincide). Devuelve {i: j} y puntaje."""
    n, m = len(a), len(b)
    H = [[0.0] * (m + 1) for _ in range(n + 1)]
    top, pos = 0.0, (0, 0)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = 2.0 if (a[i - 1] is not None and a[i - 1] == b[j - 1]) else -1.0
            h = max(0.0, H[i - 1][j - 1] + s, H[i - 1][j] - 1, H[i][j - 1] - 1)
            H[i][j] = h
            if h > top:
                top, pos = h, (i, j)
    i, j = pos
    mp = {}
    while i > 0 and j > 0 and H[i][j] > 0:
        s = 2.0 if (a[i - 1] is not None and a[i - 1] == b[j - 1]) else -1.0
        if abs(H[i][j] - (H[i - 1][j - 1] + s)) < 1e-9:
            mp[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif abs(H[i][j] - (H[i - 1][j] - 1)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return mp, top


def window_idx(best):
    groups = best["groups"]
    idx = set()
    for gi in list(best["assign"].values()) + list(best["others"]):
        idx.update(range(groups[gi]["start"], groups[gi]["end"] + 1))
    return idx


def mapped_window_score(cords_b, idx_b):
    """Mejor puntaje de B entre las ventanas cuyas cuerdas solapan más con idx_b."""
    groups = signature.groups_of(cords_b)
    best_j, best_r = -1, None
    for layout, assign, others in signature.windows(groups):
        r = signature.score_window(cords_b, groups, layout, assign, others)
        if r is None:
            continue
        w = set()
        for gi in list(assign.values()) + list(others):
            w.update(range(groups[gi]["start"], groups[gi]["end"] + 1))
        jac = len(w & idx_b) / len(w | idx_b) if (w | idx_b) else 0
        if jac > best_j + 1e-12 or (abs(jac - best_j) < 1e-12 and r["score"] > best_r["score"]):
            best_j, best_r = jac, r
    return best_j, (best_r or {}).get("score")


def binom_tail(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def fmt(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    by_kh = {r["kh"]: r for r in records.values()}
    amap = alias_map(args.data)
    hu = dict(signature.M_SUM)
    basev = [hu[r] for r in ROLES]
    perms = sorted(set(itertools.permutations(basev)) - {tuple(basev)})
    assert len(perms) == 179, len(perms)

    def resolve(al):
        qid, khs, prov = amap[al]
        kh = khs[0] if khs else None
        return kh, prov, by_kh.get(kh)

    cache = {}

    def evaluate(al):
        if al in cache:
            return cache[al]
        kh, prov, rec = resolve(al)
        row = {"alias": al, "kh": kh, "prov": prov, "n": 0, "ng": 0, "estado": "sin cuerdas de nivel 1",
               "score": None, "p": None, "nev": 0, "pesp": None, "best": None}
        if rec is not None:
            cords = rec["cords"]
            best, st, ng = status_of(cords)
            row.update(n=len(cords), ng=ng, estado=st, best=best)
            if best:
                row["score"] = best["score"]
                row["p"], row["nev"] = pcond(best["score"], cords)
                if row["p"] is None:
                    row["estado"] = "mezclas insuficientes"
                row["pesp"] = p_esp(cords, perms, hu)
        cache[al] = row
        return row

    def table(rows):
        print("| alias | KH | colgantes | grupos | estado | puntaje | p cond. (evaluables) | p_esp |")
        print("|---|---|---|---|---|---|---|---|")
        for r in rows:
            print(f"| {r['alias']} | {r['kh']} | {r['n']} | {r['ng']} | {r['estado']} | {fmt(r['score'], 4)} | "
                  f"{fmt(r['p'])} ({r['nev']}) | {fmt(r['pesp'])} |")

    verdicts = {}
    for name, spec in LOTS.items():
        rows = [evaluate(a) for a in spec["alias"]]
        print(f"\n## {name}  (candidato {spec['candidato']})")
        table(rows)
        tested = [r for r in rows if r["p"] is not None]
        val = [r for r in tested if r["p"] < ALPHA]
        cand = evaluate(spec["candidato"])
        cand_ok = cand["p"] is not None and cand["p"] < ALPHA
        esp = [r for r in tested if r["pesp"] is not None and r["pesp"] < ALPHA]
        k, n = len(val), len(tested)
        if n <= 1:
            v = "no decidible (un solo evaluable en el lote)"
        elif k / n >= 0.5:
            v = "rasgo de lote"
        elif cand_ok and k == 1:
            v = "rasgo del cordón"
        else:
            v = "ni uno ni otro"
        verdicts[name] = v
        print(f"evaluables con p: {n} · validan (p<0,05): {k} {[r['kh'] for r in val]} · "
              f"p_esp<0,05: {[r['kh'] for r in esp]} · no evaluados: {len(rows) - len(tested)}")
        if n:
            print(f"P(>= {k} de {n} validan | tasa del corpus {BASE_RATE:.3f}) = {binom_tail(k, n, BASE_RATE):.3f}")
        print(f"CLASIFICACIÓN: {v}")

    name, als = INFO_LOT
    print(f"\n## {name}")
    table([evaluate(a) for a in als])

    print("\n## Pares «match»: ¿la mejor ventana cae en cuerdas correspondientes?")
    for a, b in PAIRS:
        ra, rb = evaluate(a), evaluate(b)
        ca = by_kh[ra["kh"]]["cords"]
        cb = by_kh[rb["kh"]]["cords"]
        va = [c["value"] for c in ca]
        vb = [c["value"] for c in cb]
        mp, sc = sw_align(va, vb)
        eq = sum(1 for i, j in mp.items() if va[i] is not None and va[i] == vb[j])
        print(f"\n{a} ({ra['kh']}, {len(ca)} colgantes) ↔ {b} ({rb['kh']}, {len(cb)} colgantes)")
        if mp:
            ia, ja = min(mp), min(mp.values())
            print(f"  alineamiento: {len(mp)} pares, {eq} con el mismo valor ({eq / len(mp):.0%}); "
                  f"tramo {a} {ia}–{max(mp)} ↔ {b} {ja}–{max(mp.values())}")
        for x, y, rx, cx, cy, m in ((a, b, ra, ca, cb, mp), (b, a, rb, cb, ca, {j: i for i, j in mp.items()})):
            if not rx["best"]:
                print(f"  {x}: sin ventana evaluable")
                continue
            wx = window_idx(rx["best"])
            mapped = {m[i] for i in wx if i in m}
            cover = len(mapped) / len(wx)
            ry = cache[y]
            line = (f"  mejor ventana de {x}: cuerdas {min(wx)}–{max(wx)} ({rx['best']['layout']}, "
                    f"puntaje {rx['score']:.4f}); {cover:.0%} de sus cuerdas tienen correspondiente en {y}")
            if mapped and ry["best"]:
                wy = window_idx(ry["best"])
                jac = len(mapped & wy) / len(mapped | wy)
                jbest, sco = mapped_window_score(cy, mapped)
                line += (f"; solapamiento con la mejor ventana de {y} (cuerdas {min(wy)}–{max(wy)}): "
                         f"Jaccard {jac:.2f}; ventana de {y} más parecida a la correspondiente: "
                         f"Jaccard {jbest:.2f}, puntaje {fmt(sco, 4)}")
            print(line)

    print("\n## Veredicto H32")
    for k, v in verdicts.items():
        print(f"- {k}: {v}")
    print(f"\n({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
