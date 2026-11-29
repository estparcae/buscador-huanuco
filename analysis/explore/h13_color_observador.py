"""H13 · Color y observador (Explorador B, iteración 5).

Criterio declarado en loop/STATE.md antes de correr:
  (1) Familias gruesas: claro = W (familia A) y Bc; oscuro = Bo, Z (negro), M (gris);
      color = H, G, L, R, N, Y; sin dato = '?'. Se reemplaza colors.family en tiempo de
      ejecución por la clase gruesa y se recalcula la referencia del modelo (M_RELS, M_HOMOG)
      con la misma función, para que modelo y registros usen la misma escala. Sensibilidad:
      registros en clases gruesas contra la referencia fina original del modelo.
      Se re-puntúan los evaluables (v2) y se calcula p condicional dentro del registro:
      2.000 mezclas (semilla 1549) para los finalistas KH0494, KH0008, KH0480, KH0131, KH0408,
      KH0321; 500 (semilla 1549) para el resto. Mínimo 20 mezclas evaluables.
      KH0008 «se sostiene» si p < 0,05 a 2.000 Y queda en el top 5 por puntaje entre los
      validados (p < 0,05), como en el ranking de run.py.
  (2) Efecto del observador: registrador = prefijo del alias (AS = Ascher, UR = Urton/KDB,
      PE, QU: se listan). Por registrador: componente `color` de la mejor ventana (v2, fino y
      grueso), parte de validados (p_mezcla de results/ranking.csv, v2) y número de códigos de
      color distintos por registro (todos los registros, cuerdas de nivel 1 cargadas).
      Pruebas: Kruskal-Wallis con p por permutación de etiquetas (10.000, semilla 13) y Fisher
      exacto AS vs UR para la parte de validados.
  (3) KH0008: registrador, códigos de la ventana, familias dominantes por grupo en fino,
      grueso y «marrones unidos» (Bc y Bo = marrón; AB/MB/KB… una sola familia); puntaje y
      p a 2.000 con marrones unidos.

Uso (desde la raíz del repo): python3 explore/h13_color_observador.py --data <corpus>
Solo librería estándar.
"""
import argparse
import csv
import os
import random
import re
import sys
import time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from quipu import colors, load, null, signature  # noqa: E402
from esceptico_iter4 import fisher  # noqa: E402

FINAL = ["KH0494", "KH0008", "KH0480", "KH0131", "KH0408", "KH0321"]
REPS_F, REPS_R, SEED, MIN_EV, ALPHA = 2000, 500, 1549, 20, 0.05
N_PERM, SEED_PERM = 10_000, 13

COARSE = {"A": "claro", "Bc": "claro", "Bo": "oscuro", "Z": "oscuro", "M": "oscuro",
          "H": "color", "G": "color", "L": "color", "R": "color", "N": "color", "Y": "color"}
BROWN = {"Bc": "B", "Bo": "B"}

_fine_family = colors.family
_cache = {}


def make_family(mapping):
    def fam(pattern):
        key = (id(mapping), pattern)
        if key not in _cache:
            f = _fine_family(pattern)
            _cache[key] = mapping.get(f, f) if mapping is not None else f
        return _cache[key]
    return fam


ORIG_REF = (signature.M_FEATS, signature.M_RELS, signature.M_HOMOG)


def set_mode(mapping, recompute_ref=True):
    colors.family = make_family(mapping) if mapping is not None else _fine_family
    if recompute_ref:
        signature.M_FEATS, signature.M_RELS, signature.M_HOMOG = signature._model_reference()
    else:
        signature.M_FEATS, signature.M_RELS, signature.M_HOMOG = ORIG_REF


def score_fn(cords):
    b = signature.best_match(cords)[0]
    return b["score"] if b else None


def pcond(obs, reps):
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return None, len(v)
    return (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def run_mode(records, ev, kh, fin_keys, label):
    t = time.time()
    best = {k: signature.best_match(records[k]["cords"])[0] for k in ev}
    ev_m = [k for k in ev if best[k] is not None]
    fin = [k for k in fin_keys if k in ev_m]
    rest = [k for k in ev_m if k not in fin]
    rf = null.replicate_scores({k: records[k] for k in fin}, score_fn, REPS_F, seed=SEED)
    rr = null.replicate_scores({k: records[k] for k in rest}, score_fn, REPS_R, seed=SEED)
    reps = {**rf, **rr}
    P = {k: pcond(best[k]["score"], reps[k]) for k in ev_m}
    print(f"[{label}] evaluables {len(ev_m)} · mezclas {time.time() - t:.0f} s · "
          f"p calculable {sum(P[k][0] is not None for k in ev_m)} · p<0,05 "
          f"{sum(P[k][0] is not None and P[k][0] < ALPHA for k in ev_m)}")
    return best, P


def ranks(best, P):
    raw = sorted(best, key=lambda k: (-best[k]["score"], P[k][0] if P[k][0] is not None else 1))
    val = [k for k in raw if P[k][0] is not None and P[k][0] < ALPHA]
    return raw, val


def kruskal(values_by_group):
    allv = sorted((v, g) for g, vs in values_by_group.items() for v in vs)
    n = len(allv)
    rk = [0.0] * n
    i = 0
    ties = 0.0
    while i < n:
        j = i
        while j + 1 < n and allv[j + 1][0] == allv[i][0]:
            j += 1
        for t in range(i, j + 1):
            rk[t] = (i + j) / 2 + 1
        m = j - i + 1
        ties += m ** 3 - m
        i = j + 1
    sums, cnt = defaultdict(float), Counter()
    for (v, g), r in zip(allv, rk):
        sums[g] += r
        cnt[g] += 1
    h = 12 / (n * (n + 1)) * sum(sums[g] ** 2 / cnt[g] for g in cnt) - 3 * (n + 1)
    c = 1 - ties / (n ** 3 - n) if n > 1 else 1
    return h / c if c > 0 else 0.0


def kw_perm(values_by_group, seed=SEED_PERM, n=N_PERM):
    groups = {g: v for g, v in values_by_group.items() if v}
    obs = kruskal(groups)
    labels = [g for g, vs in groups.items() for _ in vs]
    vals = [v for vs in groups.values() for v in vs]
    rng = random.Random(seed)
    ge = 0
    for _ in range(n):
        rng.shuffle(labels)
        d = defaultdict(list)
        for g, v in zip(labels, vals):
            d[g].append(v)
        ge += kruskal(d) >= obs - 1e-12
    return obs, (1 + ge) / (1 + n)


def med(x):
    s = sorted(x)
    if not s:
        return float("nan")
    m = len(s) // 2
    return s[m] if len(s) % 2 else (s[m - 1] + s[m]) / 2


def recorder(alias):
    m = re.match(r"[A-Za-z]+", alias or "")
    return m.group(0) if m else "(sin alias)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    t0 = time.time()
    records, _ = load.load(os.path.join(args.data, "medium/quipus.sqlite"))
    kh = {k: r["kh"] for k, r in records.items()}
    rec_of = {k: recorder(r["alias"]) for k, r in records.items()}

    # ---------------- (1) fino (v2) vs grueso ----------------
    set_mode(None)
    ev = [k for k in records if signature.best_match(records[k]["cords"])[0]]
    by_kh = {kh[k]: k for k in ev}
    fin_keys = [by_kh[x] for x in FINAL]
    print(f"registros {len(records)} · evaluables v2 {len(ev)} · no evaluados {len(records) - len(ev)}")
    print("Referencia del modelo (fina): " + ", ".join(
        f"{a}-{b}:{'=' if v else '≠'}" for (a, b), v in sorted(signature.M_RELS.items())))

    best_f, P_f = run_mode(records, ev, kh, fin_keys, "fino v2")
    set_mode(COARSE, recompute_ref=True)
    print("Referencia del modelo (gruesa): " + ", ".join(
        f"{a}-{b}:{'=' if v else '≠'}" for (a, b), v in sorted(signature.M_RELS.items()))
          + f" · homog {signature.M_HOMOG:.3f}")
    best_c, P_c = run_mode(records, ev, kh, fin_keys, "grueso")
    set_mode(COARSE, recompute_ref=False)
    best_s, P_s = run_mode(records, ev, kh, fin_keys, "grueso + referencia fina (sensib.)")
    set_mode(None)

    out = {}
    for name, (b, P) in {"fino": (best_f, P_f), "grueso": (best_c, P_c), "sensib": (best_s, P_s)}.items():
        raw, val = ranks(b, P)
        out[name] = (b, P, raw, val)
        print(f"  {name}: validados {len(val)}; top 5 validados por puntaje: "
              f"{[kh[k] for k in val[:5]]}; 6.º {kh[val[5]] if len(val) > 5 else '—'}")

    print("\n[1] KH | modo | puntaje | estructura | patrones | color | p [mezclas ev] | puesto bruto | "
          "puesto entre validados")
    for k in fin_keys:
        for name in ("fino", "grueso", "sensib"):
            b, P, raw, val = out[name]
            r = b[k]
            p, n = P[k]
            pv = (val.index(k) + 1) if k in val else "—"
            print(f"{kh[k]} | {name} | {r['score']:.4f} | {r['estructura']:.3f} | {r['patrones']:.3f} | "
                  f"{r['color']:.3f} | {('%.4f' % p) if p is not None else '—'} [{n}] | "
                  f"{raw.index(k) + 1}/{len(raw)} | {pv}")
    b, P, raw, val = out["grueso"]
    k8 = by_kh["KH0008"]
    sost = P[k8][0] is not None and P[k8][0] < ALPHA and k8 in val[:5]
    print(f"KH0008 se sostiene (p<0,05 a 2.000 y top 5 validados, grueso): {'SÍ' if sost else 'NO'}")
    # entradas/salidas de validados
    vf, vc = set(out["fino"][3]), set(out["grueso"][3])
    print(f"validados que se pierden con grueso: {sorted(kh[k] for k in vf - vc)}; "
          f"que se ganan: {sorted(kh[k] for k in vc - vf)}")
    dcol = [best_c[k]["color"] - best_f[k]["color"] for k in ev]
    print(f"cambio medio del componente color (grueso - fino) en {len(ev)} evaluables: "
          f"{sum(dcol) / len(dcol):+.3f} (mediana {med(dcol):+.3f})")

    # ---------------- (2) observador ----------------
    print("\n[2] Registradores (prefijo del alias): todos los registros con cuerdas")
    allrec = Counter(rec_of.values())
    evrec = Counter(rec_of[k] for k in ev)
    pv2 = {}
    rk = os.path.join(ROOT, "results/ranking.csv")
    for row in csv.DictReader(open(rk, encoding="utf-8")):
        if row["p_mezcla"]:
            pv2[row["registro"]] = float(row["p_mezcla"])
    print(f"  p v2 leídos de results/ranking.csv: {len(pv2)}")
    codes_by, ncodes_by, mixed_by, unk_by = defaultdict(Counter), defaultdict(list), defaultdict(list), \
        defaultdict(list)
    for k, r in records.items():
        cs = set()
        nm = nu = 0
        for c in r["cords"]:
            comp = colors.components(c["color"])
            cs.update(comp)
            nm += len(comp) > 1
            nu += not comp
        g = rec_of[k]
        ncodes_by[g].append(len(cs))
        mixed_by[g].append(nm / len(r["cords"]))
        unk_by[g].append(nu / len(r["cords"]))
        codes_by[g].update(cs)
    groups = sorted(allrec, key=lambda g: -allrec[g])
    print("  reg | registros | evaluables | con p v2 | validados v2 | color fino mediana | color grueso "
          "mediana | códigos distintos mediana | % cuerdas mezcladas | % sin color")
    colf = defaultdict(list)
    colc = defaultdict(list)
    for k in ev:
        colf[rec_of[k]].append(best_f[k]["color"])
        colc[rec_of[k]].append(best_c[k]["color"])
    wp = defaultdict(lambda: [0, 0])
    for k in ev:
        if k in pv2:
            wp[rec_of[k]][1] += 1
            wp[rec_of[k]][0] += pv2[k] < ALPHA
    for g in groups:
        print(f"  {g} | {allrec[g]} | {evrec[g]} | {wp[g][1]} | {wp[g][0]} | {med(colf[g]):.3f} | "
              f"{med(colc[g]):.3f} | {med(ncodes_by[g])} | {100 * sum(mixed_by[g]) / len(mixed_by[g]):.1f} | "
              f"{100 * sum(unk_by[g]) / len(unk_by[g]):.1f}")
    for g in groups:
        print(f"  códigos más frecuentes {g}: {codes_by[g].most_common(12)}")
    h, p = kw_perm(colf)
    print(f"  Kruskal-Wallis color fino (evaluables) por registrador: H {h:.2f}, p perm {p:.4f}")
    h, p = kw_perm(colc)
    print(f"  Kruskal-Wallis color grueso: H {h:.2f}, p perm {p:.4f}")
    dc = defaultdict(list)
    for k in ev:
        dc[rec_of[k]].append(best_c[k]["color"] - best_f[k]["color"])
    h, p = kw_perm(dc)
    print(f"  Kruskal-Wallis cambio (grueso - fino): H {h:.2f}, p perm {p:.4f}; medianas "
          + ", ".join(f"{g} {med(dc[g]):+.3f}" for g in groups if dc[g]))
    h, p = kw_perm(ncodes_by)
    print(f"  Kruskal-Wallis códigos distintos por registro (todos): H {h:.2f}, p perm {p:.4f}")
    h, p = kw_perm({g: [best_f[k]["score"] for k in ev if rec_of[k] == g] for g in groups})
    print(f"  Kruskal-Wallis puntaje total fino por registrador: H {h:.2f}, p perm {p:.4f}")
    if wp["AS"][1] and wp["UR"][1]:
        a, n1, c, n2 = wp["AS"][0], wp["AS"][1], wp["UR"][0], wp["UR"][1]
        p1, p2 = fisher(a, n1, c, n2)
        print(f"  Fisher validados v2 AS {a}/{n1} vs UR {c}/{n2}: una cola {p1:.4f}, dos colas {p2:.4f}")
        vc_ = defaultdict(lambda: [0, 0])
        for k in ev:
            if P_c[k][0] is not None:
                vc_[rec_of[k]][1] += 1
                vc_[rec_of[k]][0] += P_c[k][0] < ALPHA
        a, n1, c, n2 = vc_["AS"][0], vc_["AS"][1], vc_["UR"][0], vc_["UR"][1]
        p1, p2 = fisher(a, n1, c, n2)
        print(f"  Fisher validados grueso AS {a}/{n1} vs UR {c}/{n2}: una cola {p1:.4f}, dos colas {p2:.4f}"
              f"; otros: " + ", ".join(f"{g} {vc_[g][0]}/{vc_[g][1]}" for g in groups if g not in ("AS", "UR")))
    # top del color fino por registrador
    topc = sorted(ev, key=lambda k: -best_f[k]["color"])[:10]
    print("  top 10 por componente color fino: " + ", ".join(f"{kh[k]}({rec_of[k]} {best_f[k]['color']:.3f})"
                                                           for k in topc))

    # ---------------- (3) KH0008 ----------------
    r = records[k8]
    print(f"\n[3] KH0008 · alias {r['alias']} (registrador {rec_of[k8]}) · museo {r['museum']} · "
          f"procedencia {r['provenance']}")
    bf = best_f[k8]
    groups_f = bf["groups"]
    print(f"  ventana {bf['layout']} · grupos asignados " + ", ".join(
        f"m{ro}=g{groups_f[i]['gid']}" for ro, i in sorted(bf["assign"].items())))
    lo, hi = bf["span"]
    wc = Counter()
    for c in r["cords"][lo:hi + 1]:
        wc[c["color"]] += 1
    print(f"  códigos (patrón completo) en la ventana: {wc.most_common()}")
    modes = [("fino", None), ("grueso", COARSE), ("marrones unidos", BROWN)]
    for name, mp in modes:
        set_mode(mp)
        gs = signature.groups_of(r["cords"])
        line = []
        for ro, i in sorted(bf["assign"].items()):
            g = gs[i]
            line.append(f"m{ro}:{g['dom']}({g['homog']:.2f}) {Counter(g['fams']).most_common(3)}")
        rels = signature.color_relations(gs, bf["assign"])
        agree = sum(rels[x] == signature.M_RELS[x] for x in signature.M_RELS) / len(signature.M_RELS)
        print(f"  {name}: acuerdo de relaciones con el modelo en la misma ventana {agree:.3f}")
        for s in line:
            print(f"      {s}")
    set_mode(BROWN)
    print("  Referencia del modelo (marrones unidos): " + ", ".join(
        f"{a}-{b}:{'=' if v else '≠'}" for (a, b), v in sorted(signature.M_RELS.items())))
    bb = signature.best_match(r["cords"])[0]
    reps = null.replicate_scores({k8: r}, score_fn, REPS_F, seed=SEED)[k8]
    p, n = pcond(bb["score"], reps)
    print(f"  marrones unidos: puntaje {bb['score']:.4f} (color {bb['color']:.3f}, estructura "
          f"{bb['estructura']:.3f}) · p {('%.4f' % p) if p is not None else '—'} [{n}] · misma ventana: "
          f"{bb['assign'] == bf['assign']}")
    set_mode(None)
    print(f"\ntiempo total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
