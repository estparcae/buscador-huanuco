"""Canal secundario: alineamiento local (Smith-Waterman) de la secuencia de cuerdas.

Busca tramos del registro cuyos valores y colores repiten tramos del modelo
(p. ej. 400, 400, 150, 150, 200, 200). Prueba escalas 1, 1/10 y 10 del modelo.
Un valor vacío penaliza poco (no se sabe) y nunca cuenta como cero.
"""
from . import colors, huanuco

M_VALS = [v for _, v, _, _ in huanuco.PENDANTS]
M_FAMS = [colors.family(c) for _, _, c, _ in huanuco.PENDANTS]
GAP = -1.0
SCALES = (1.0, 0.1, 10.0)


def _sim(r, fam_r, m, fam_m):
    if r is None:
        s = -0.5
    else:
        hi = max(r, m)
        rel = abs(r - m) / hi if hi else 0
        s = 2.0 if rel == 0 else 1.0 if rel <= 0.1 else 0.0 if rel <= 0.25 else -1.0
    if fam_r == fam_m and fam_r != "?":
        s += 0.5
    return s


SELF = sum(_sim(v, f, v, f) for v, f in zip(M_VALS, M_FAMS))


def align(cords):
    vals = [c["value"] for c in cords]
    fams = [colors.family(c["color"]) for c in cords]
    best = (0.0, None)
    n, m = len(vals), len(M_VALS)
    for sc in SCALES:
        mv = [v * sc for v in M_VALS]
        prev = [0.0] * (m + 1)
        H = [prev]
        top, pos = 0.0, None
        for i in range(1, n + 1):
            cur = [0.0] * (m + 1)
            r, fr = vals[i - 1], fams[i - 1]
            for j in range(1, m + 1):
                h = max(0.0, prev[j - 1] + _sim(r, fr, mv[j - 1], M_FAMS[j - 1]),
                        prev[j] + GAP, cur[j - 1] + GAP)
                cur[j] = h
                if h > top:
                    top, pos = h, (i, j)
            H.append(cur)
            prev = cur
        if top > best[0]:
            best = (top, (sc, pos, H, mv))
    if best[1] is None:
        return {"score": 0.0, "pairs": [], "scale": None}
    sc, (i, j), H, mv = best[1]
    pairs = []
    while i > 0 and j > 0 and H[i][j] > 0:
        d = H[i - 1][j - 1] + _sim(vals[i - 1], fams[i - 1], mv[j - 1], M_FAMS[j - 1])
        if abs(H[i][j] - d) < 1e-9:
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif abs(H[i][j] - (H[i - 1][j] + GAP)) < 1e-9:
            i -= 1
        else:
            j -= 1
    pairs.reverse()
    return {"score": best[0] / SELF, "pairs": pairs, "scale": sc}


def score_only(cords):
    return align(cords)["score"]
