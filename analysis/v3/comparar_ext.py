"""Compara la firma v3 base con sus extensiones (color perceptual y divisiones de grupos).

Universo principal: firma.Huanuco() por defecto, K = 4 imputaciones, fondos por pliegue
de museo (crc32 del museo % 2) como en la prueba de humo. Variantes:
  (i)   base                    firma.score_record
  (ii)  base + color perceptual  color.window_sums con 'perceptual'
  (iii) base + divisiones        division.score_record con 'familia'
  (iv)  ambas                    division.score_record con 'perceptual'
  (ii-b) sensibilidad: color perceptual con τ = cuartil 25 (sin divisiones)

Uso: python3 v3/comparar_ext.py <carpeta quipus del corpus> [carpeta de salida]
"""
import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import multiprocessing as mp
import random
import sys
import time
import zlib

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from quipu import huanuco, load  # noqa: E402
from v3 import color, division, firma  # noqa: E402

K = 4
G = {}


def fold(r):
    return zlib.crc32((r["museum"] or "").encode()) % 2


def setup(corpus):
    color.set_lab_table(os.path.join(corpus, "large", "csv", "okr_ascher_color_dc.csv"))
    recs, _ = load.load(os.path.join(corpus, "medium", "quipus.sqlite"))
    rng = random.Random(1549)
    B = {f: firma.Background([r for r in recs.values() if fold(r) != f], rng) for f in (0, 1)}
    CB = {f: color.ColorBackground([r for r in recs.values() if fold(r) != f], random.Random(5)) for f in (0, 1)}
    q25 = {f: float(np.percentile(CB[f].adjacent_diff, 25)) for f in (0, 1)}
    CB25 = {f: color.ColorBackground([r for r in recs.values() if fold(r) != f], random.Random(5), tau=q25[f])
            for f in (0, 1)}
    G.update(recs=recs, B=B, CB=CB, CB25=CB25, H=firma.Huanuco(),
             Hl={f: color.model_lab(CB[f]) for f in (0, 1)},
             Hl25={f: color.model_lab(CB25[f]) for f in (0, 1)})


def work(key):
    r = G["recs"][key]
    f = fold(r)
    H, B = G["H"], G["B"][f]
    t0 = time.process_time()
    seed = zlib.crc32(key.encode())
    x = firma.score_record(r["cords"], H, B, random.Random(seed), K=K)
    t1 = time.process_time()
    d = division.score_record(r["cords"], H, B, random.Random(seed), K, ("familia", "perceptual"),
                              G["CB"][f], G["Hl"][f], seed=division.seed_of(key))
    t2 = time.process_time()
    p25 = color.score_record(r["cords"], H, B, random.Random(seed), K, "perceptual", G["CB25"][f], G["Hl25"][f])
    tolist = lambda a: None if a is None else [float(v) for v in a]
    return key, {
        "i": tolist(x and x["lr"]), "i_motor": tolist(d["lr_base"][0]), "ii": tolist(d["lr_base"][1]),
        "iii": tolist(d["lr"][0]), "iv": tolist(d["lr"][1]), "ii_b": tolist(p25 and p25["lr"]),
        "n_grupos": d["n_grupos"], "variantes": d["variantes"], "evaluables": d["evaluables"],
        "t_base": t1 - t0, "t_div": t2 - t1,
    }


def rankdata(x):
    x = np.asarray(x, float)
    o = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    r[o] = np.arange(len(x))
    for v in np.unique(x):  # empates: rango medio
        s = x == v
        if s.sum() > 1:
            r[s] = r[s].mean()
    return r


def spearman(a, b):
    ra, rb = rankdata(a), rankdata(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def main():
    corpus = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "results", "v3_ext")
    os.makedirs(outdir, exist_ok=True)
    T0 = time.time()
    color.selftest()
    setup(corpus)
    recs = G["recs"]
    t_setup = time.time() - T0
    keys = sorted(recs, key=lambda k: -len(recs[k]["cords"]))
    res = {}
    ctx = mp.get_context("fork")
    with ctx.Pool(4) as pool:
        for i, (k, v) in enumerate(pool.imap_unordered(work, keys, chunksize=1)):
            res[k] = v
            if (i + 1) % 50 == 0:
                print(f"{i + 1}/{len(keys)}  {time.time() - T0:.0f} s", flush=True)
    wall = time.time() - T0

    # QU1001 contra sí mismo
    m = huanuco.as_record()
    selfsc = {}
    for f in (0, 1):
        H, B = G["H"], G["B"][f]
        d = division.score_record(m["cords"], H, B, random.Random(1), K, ("familia", "perceptual"),
                                  G["CB"][f], G["Hl"][f], seed=1)
        selfsc[f] = {"i": d["lr_base"][0][0], "ii": d["lr_base"][1][0], "iii": d["lr"][0][0], "iv": d["lr"][1][0]}

    names = {"i": "base", "ii": "base + color perceptual", "iii": "base + divisiones", "iv": "ambas",
             "ii_b": "color perceptual τ=q25 (sensibilidad)"}
    lr0 = {v: {k: r[v][0] for k, r in res.items() if r[v] is not None and np.isfinite(r[v][0])} for v in names}
    evaluable = {v: len(lr0[v]) for v in names}
    # fidelidad del motor: base del motor contra firma
    common = [k for k in lr0["i"] if res[k]["i_motor"] is not None]
    fid = spearman([lr0["i"][k] for k in common], [res[k]["i_motor"][0] for k in common])
    top = {}
    for v in names:
        order = sorted(lr0[v].items(), key=lambda kv: -kv[1])
        top[v] = [{"puesto": i + 1, "kh": recs[k]["kh"], "clave": k, "procedencia": recs[k]["provenance"],
                   "grupos": res[k]["n_grupos"], "lr": round(s, 2),
                   "lr_mediana": round(float(np.median(res[k][v])), 2),
                   "variantes_lr_pos": int(sum(x > 0 for x in res[k][v]))} for i, (k, s) in enumerate(order[:10])]
    rho = {}
    for a in names:
        for b in names:
            if a < b:
                ks = [k for k in lr0[a] if k in lr0[b]]
                rho[f"{a}~{b}"] = {"n": len(ks), "spearman": round(spearman([lr0[a][k] for k in ks],
                                                                           [lr0[b][k] for k in ks]), 4)}
    rank = {v: {k: i + 1 for i, (k, _) in enumerate(sorted(lr0[v].items(), key=lambda kv: -kv[1]))} for v in names}
    changes = {}
    for v in ("ii", "iii", "iv"):
        changes[v] = [{"kh": recs[k]["kh"], "puesto_base": rank["i"].get(k), "puesto": rank[v][k]}
                      for k in list(rank[v])[:10]]
    newly = [k for k in lr0["iii"] if k not in lr0["i"]]
    t_div = sum(r["t_div"] for r in res.values())
    t_base = sum(r["t_base"] for r in res.values())
    rep = {
        "registros": len(recs), "evaluables": evaluable, "criterio_cobertura_300": {v: n >= 300 for v, n in evaluable.items()},
        "nuevos_evaluables_por_division": len(newly),
        "nuevos_por_grupos": {str(g): sum(1 for k in newly if res[k]["n_grupos"] == g) for g in sorted({res[k]["n_grupos"] for k in newly})},
        "top10": top, "spearman": rho, "cambios_top10": changes,
        "fidelidad_motor_vs_firma_spearman": round(fid, 6),
        "qu1001_contra_si_mismo": selfsc,
        "color": {f"pliegue_{f}": G["CB"][f].summary() for f in (0, 1)},
        "color_q25": {f"pliegue_{f}": G["CB25"][f].summary() for f in (0, 1)},
        "p_bg_mismo_familia": {f"pliegue_{f}": round(G["B"][f].p_samecolor, 4) for f in (0, 1)},
        "relaciones_modelo_familia": [bool(x) for x in G["H"].rel],
        "relaciones_modelo_perceptual": {f"pliegue_{f}": [bool(x) for x in G["Hl"][f]["rel"]] for f in (0, 1)},
        "relaciones_modelo_perceptual_q25": {f"pliegue_{f}": [bool(x) for x in G["Hl25"][f]["rel"]] for f in (0, 1)},
        "dE00_modelo": [round(float(x), 1) for x in G["Hl"][0]["dE"]],
        "pares_modelo": G["Hl"][0]["pairs"],
        "calibracion": color.calibration(os.path.join(corpus, "large", "csv"), recs),
        "tiempo": {"pared_s": round(wall, 1), "preparacion_s": round(t_setup, 1),
                   "cpu_base_y_ii_s": round(t_base, 1), "cpu_divisiones_iii_iv_s": round(t_div, 1)},
        "parametros": {"K": K, "P_split": division.P_SPLIT, "max_splits": division.MAX_SPLITS,
                       "topes_variantes": division.CAPS, "P_H_color": G["H"].p_color},
    }
    with open(os.path.join(outdir, "comparacion.json"), "w") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1, default=str)
    with open(os.path.join(outdir, "lr_por_registro.json"), "w") as fh:
        json.dump(res, fh)
    write_md(rep, names, os.path.join(outdir, "comparacion.md"))
    print(json.dumps({"evaluables": evaluable, "spearman": rho, "tiempo": rep["tiempo"]}, ensure_ascii=False, indent=1))


def write_md(rep, names, path):
    L = ["# Firma v3: extensiones (color perceptual y divisiones)", ""]
    L.append(f"Registros: {rep['registros']}. Tiempo de pared: {rep['tiempo']['pared_s']} s.")
    L.append("")
    L.append("| Variante | Evaluables | ≥ 300 |")
    L.append("|---|---|---|")
    for v, n in rep["evaluables"].items():
        L.append(f"| {names[v]} | {n} | {'sí' if n >= 300 else 'no'} |")
    L.append("")
    L.append(f"Nuevos evaluables por divisiones: {rep['nuevos_evaluables_por_division']} {rep['nuevos_por_grupos']}.")
    L.append(f"Fidelidad del motor de extensiones contra firma (Spearman de la base): {rep['fidelidad_motor_vs_firma_spearman']}.")
    L.append("")
    L.append("## Spearman del LR (variante original) entre variantes")
    L.append("")
    for k, v in rep["spearman"].items():
        a, b = k.split("~")
        L.append(f"- {names[a]} ~ {names[b]}: {v['spearman']} (n = {v['n']})")
    for v, rows in rep["top10"].items():
        L += ["", f"## Top 10 · {names[v]}", "", "| # | KH | procedencia | grupos | LR | mediana | variantes LR>0 |", "|---|---|---|---|---|---|---|"]
        for r in rows:
            L.append(f"| {r['puesto']} | {r['kh']} | {r['procedencia'] or ''} | {r['grupos']} | {r['lr']} | {r['lr_mediana']} | {r['variantes_lr_pos']} |")
    L += ["", "## Color", "", "```", json.dumps({k: rep[k] for k in ("color", "color_q25", "p_bg_mismo_familia",
          "relaciones_modelo_familia", "relaciones_modelo_perceptual", "dE00_modelo")}, ensure_ascii=False, indent=1), "```"]
    L += ["", "## Calibración entre registradores", "", "```", json.dumps(rep["calibracion"], ensure_ascii=False, indent=1), "```"]
    with open(path, "w") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
