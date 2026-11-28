"""H27 · El objeto compuesto Berlín VA 42607 leído como un solo quipu.

Partes en el corpus (okr_khipu_main): KH0479 = VA42607(B) UR243, KH0480 = VA42607(C) UR244,
KH0481 = VA42607(D) UR245, KH0482 = «VA 42607 d» UR246. (KH0478 = VA42607(A) UR242 tiene
procedencia «Ica» y no tiene nota de unión: queda fuera del criterio declarado; se informa aparte.)

Criterio declarado ANTES de puntuar (iter 4, 03:10):
  1. Leer las notas de la fuente (okr_khipu_main.NOTES, okr_primary_cord.NOTES y ATTACHED_TO_ID).
     Si dan un ORDEN lineal de lectura, concatenar en ese orden.
  2. Si no lo dan, concatenar en orden KH0479 -> KH0480 -> KH0481 -> KH0482 (A) y la alternativa
     sin KH0481 (B: KH0479 -> KH0480 -> KH0482), que se toma como duplicado de KH0482 solo si
     comparten >= 80 % de la secuencia de valores alineada (criterio H01; LCS / largo menor).
     B se corre igual como sensibilidad y se dice si la condición de duplicado se cumple.
  3. Cada sub-registro conserva sus grupos: el id de grupo pasa a ser (KH, okr_group_id), así dos
     grupos de partes distintas nunca se funden. Misma firma (quipu.signature.best_match), mismas
     cuerdas (v2: sin no colgantes, sin grupo 0, vacío = None).
  4. p condicional: 500 mezclas de las cuerdas de nivel 1 dentro del objeto completo
     (quipu.null.shuffled), semilla 1549, solo mezclas evaluables, mínimo 20.
  5. Veredicto frente a KH0480 solo (mismo procedimiento): «mantiene» si el puntaje del objeto está
     a ±0,01 del de KH0480 y p < 0,05; «refuerza» si sube > 0,01 con p < 0,05; «pierde» si p >= 0,05
     o baja > 0,01. Se informa dónde cae la mejor ventana (dentro de KH0480 o cruzando partes).

Uso (desde la raíz del repo): python3 explore/h27_va42607.py --data <corpus open-quipu/quipus>
Solo librería estándar.
"""
import argparse
import csv
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from quipu import load, null, signature  # noqa: E402

PARTS = ["KH0479", "KH0480", "KH0481", "KH0482"]
EXTRA = "KH0478"
REPS, SEED, MIN_EV = 500, 1549, 20


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def notes(data):
    base = os.path.join(data, "large", "csv")
    main = read_csv(os.path.join(base, "okr_khipu_main.csv"))
    sel = {r["KHIPU_ID"]: r for r in main if r["OKR_NUM"] in PARTS + [EXTRA]}
    print("== Notas de la fuente")
    for kid, r in sorted(sel.items(), key=lambda x: x[1]["OKR_NUM"]):
        print(f'{r["OKR_NUM"]} {r["INVESTIGATOR_NUM"]} {r["MUSEUM_NUM"]!r} prov={r["PROVENANCE"]} '
              f'dup={r["DUPLICATE_FLAG"]}/{r["DUPLICATE_ID"]}')
        if r["NOTES"].strip():
            print("   main:", " ".join(r["NOTES"].split()))
    seen = set()
    for r in read_csv(os.path.join(base, "okr_primary_cord.csv")):
        if r["KHIPU_ID"] in sel and (r["KHIPU_ID"], r["PCORD_ID"]) not in seen:
            seen.add((r["KHIPU_ID"], r["PCORD_ID"]))
            att = r["ATTACHED_TO_ID"].split(".")[0]
            att_kh = sel[att]["OKR_NUM"] if att in sel else (att or "-")
            print(f'   {sel[r["KHIPU_ID"]]["OKR_NUM"]} cordel principal {r["PCORD_LENGTH"]} cm, '
                  f'atado a: {att_kh}; nota: {" ".join(r["NOTES"].split()) or "-"}')
    ap = [r for r in read_csv(os.path.join(base, "okr_cord.csv"))
          if r["KHIPU_ID"] in sel and r["CORD_LEVEL"] == "1"]
    nz = sum(1 for r in ap if (r["ATTACH_POS"] or "0") not in ("0", "0.0"))
    print(f"   ATTACH_POS distinto de 0 en {nz} de {len(ap)} cuerdas de nivel 1 de estas fichas")


def lcs(a, b):
    m = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a)):
        for j in range(len(b)):
            m[i + 1][j + 1] = m[i][j] + 1 if a[i] == b[j] else max(m[i][j + 1], m[i + 1][j])
    return m[-1][-1]


def concat(byk, khs):
    out = []
    for kh in khs:
        for c in byk[kh]["cords"]:
            d = dict(c)
            d["group"] = (kh, c["group"])
            d["src"] = kh
            out.append(d)
    return out


def score(cords):
    return (signature.best_match(cords)[0] or {}).get("score")


def pcond(cords):
    obs = score(cords)
    if obs is None:
        return None, None, 0
    rng = random.Random(SEED)
    reps = [score(null.shuffled(cords, rng)) for _ in range(REPS)]
    v = [s for s in reps if s is not None]
    if len(v) < MIN_EV:
        return obs, None, len(v)
    return obs, (1 + sum(s >= obs - 1e-12 for s in v)) / (1 + len(v)), len(v)


def describe(name, cords):
    b, ok, inc = signature.best_match(cords)
    obs, p, nev = pcond(cords)
    print(f"\n== {name}: {len(cords)} colgantes, {len(signature.groups_of(cords))} grupos, "
          f"ventanas evaluadas {ok}, incompletas {inc}")
    if b is None:
        print("   sin ventana evaluable")
        return None
    lo, hi = b["span"]
    srcs = sorted({cords[i]["src"] for i in range(lo, hi + 1)}, key=([EXTRA] + PARTS).index)
    roles = {r: b["groups"][b["assign"][r]]["cords"][0]["src"] for r in signature.ROLES}
    ptxt = "sin p (mezclas insuficientes)" if p is None else f"p {p:.3f}"
    print(f"   puntaje {obs:.4f} (estr {b['estructura']:.3f} · patr {b['patrones']:.3f} · color {b['color']:.3f}) "
          f"{ptxt} con {nev} mezclas evaluables de {REPS}")
    print(f"   ventana {b['layout']} cuerdas {lo}-{hi}; partes en la ventana: {srcs}; rol->parte {roles}")
    print(f"   sumas {b['sums']}")
    return {"score": obs, "p": p, "nev": nev, "srcs": srcs}


def verdict(obj, ref):
    if obj is None or obj["p"] is None:
        return "no evaluable"
    d = obj["score"] - ref["score"]
    if obj["p"] >= 0.05 or d < -0.01:
        return "pierde"
    return "refuerza" if d > 0.01 else "mantiene"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    notes(a.data)
    records, _ = load.load(os.path.join(a.data, "medium", "quipus.sqlite"))
    byk = {r["kh"]: r for r in records.values()}
    missing = [k for k in PARTS if k not in byk]
    print("\nPartes sin colgantes v2:", missing or "ninguna")

    v1 = [c["value"] for c in byk["KH0481"]["cords"]]
    v2 = [c["value"] for c in byk["KH0482"]["cords"]]
    r = lcs(v1, v2) / min(len(v1), len(v2))
    print(f"\nKH0481 ({len(v1)} col.) vs KH0482 ({len(v2)} col.): LCS de valores / largo menor = {r:.2f} "
          f"-> duplicado {'SÍ' if r >= 0.8 else 'NO'} (umbral 0,80)")

    ref = describe("KH0480 solo", concat(byk, ["KH0480"]))
    for k in ("KH0479", "KH0481", "KH0482"):
        describe(f"{k} solo", concat(byk, [k]))
    resA = describe("A · KH0479→KH0480→KH0481→KH0482", concat(byk, PARTS))
    resB = describe("B · KH0479→KH0480→KH0482 (sin KH0481)", concat(byk, ["KH0479", "KH0480", "KH0482"]))
    resC = describe("Sensibilidad · con KH0478 al inicio (A→D)", concat(byk, [EXTRA] + PARTS)) \
        if EXTRA in byk else None
    print("\n== Veredicto frente a KH0480 solo")
    for n, res in (("A", resA), ("B", resB), ("con KH0478", resC)):
        if res:
            inside = res["srcs"] == ["KH0480"]
            print(f"   {n}: {verdict(res, ref)} (Δ puntaje {res['score'] - ref['score']:+.4f}; "
                  f"ventana {'solo dentro de KH0480' if inside else 'cruza ' + '+'.join(res['srcs'])})")


if __name__ == "__main__":
    main()
