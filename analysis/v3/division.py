"""Fase 3 (cobertura) de la firma v3: dividir grupos registrados.

Un registro con menos de 6 grupos no cabe en ninguna alineación de firma (cada segmento
del modelo toma al menos un grupo). Aquí un grupo registrado puede partirse en dos
unidades en cualquier límite entre cuerdas, con estas reglas (declaradas):

- como mucho 2 divisiones por registro y sentido (dos en el mismo grupo lo parten en tres);
- prior de cada división: 0,05 (log-prior log 0,05 por división);
- se aplica SIEMPRE, a todos los registros, para que la comparación con la base sea justa;
- variantes: todas las elecciones de 0, 1 o 2 puntos de corte; si son más de 300
  (sin contar la variante sin cortes), se muestrean con semilla fija por registro:
  hasta 100 de un corte y el resto de dos cortes, uniformes dentro de cada clase;
- combinación: LR = log[ (1·e^{LR_0} + 0,05·media_1(e^{LR_k}) + 0,05²·media_2(e^{LR_k})) / Z ]
  con Z = 1 + 0,05 + 0,05² fijo para todos los registros. Es la media log-exp sobre las
  variantes con el prior incluido; la media dentro de cada clase hace que el muestreo no
  cambie el peso de la clase. Una clase sin variantes evaluables aporta 0 (no se
  renormaliza): un registro que solo se evalúa con dos cortes paga log(0,05²/Z) ≈ −6,0.
- cada variante se puntúa con el mismo motor que firma.score_direction (color.window_sums,
  que lo reproduce exactamente), en los dos sentidos de lectura, y los sentidos se
  combinan como en firma.score_record. Para no repetir trabajo, las ventanas de una
  variante que no tocan los grupos partidos se toman de la pasada sin cortes (son las
  mismas ventanas con el mismo contenido); solo se puntúan las ventanas nuevas.
"""
import itertools
import math
import random
import zlib

import numpy as np

from v3 import color, firma

P_SPLIT = 0.05
LOG_P_SPLIT = math.log(P_SPLIT)
MAX_SPLITS = 2
MAX_VARIANTS = 300
MAX_ONE = 100
# Tope por tamaño: 300 donde la división da cobertura; menos en registros grandes,
# donde la variante sin cortes ya es evaluable y las divisiones pesan 0,05 o menos.
CAPS = [(12, 300), (30, 60), (10 ** 9, 30)]
CLASS_W = np.array([1.0, P_SPLIT, P_SPLIT ** 2])
LOGZ = math.log(CLASS_W.sum())


def boundaries(groups):
    """Puntos de corte posibles: (índice de grupo, cuerdas a la izquierda)."""
    return [(gi, c) for gi, g in enumerate(groups) for c in range(1, g["n"])]


def split_sets(groups, seed, cap=MAX_VARIANTS):
    """Listas de cortes (0, 1 o 2) con el tope de MAX_VARIANTS."""
    b = boundaries(groups)
    n1 = len(b)
    n2 = n1 * (n1 - 1) // 2
    if n1 + n2 <= cap:
        return [()] + [(x,) for x in b] + list(itertools.combinations(b, 2)), False
    rng = random.Random(seed)
    one = min(MAX_ONE, cap // 3)
    ones = [(x,) for x in (b if n1 <= one else rng.sample(b, one))]
    k2 = min(cap - len(ones), n2)
    seen, twos = set(), []
    while len(twos) < k2:  # pares distintos, uniformes
        i, j = sorted(rng.sample(range(n1), 2))
        if (i, j) not in seen:
            seen.add((i, j))
            twos.append((b[i], b[j]))
    return [()] + ones + twos, True


def apply_splits(groups, cuts):
    """Nueva lista de grupos, índices originales partidos y posiciones nuevas (en la lista nueva)."""
    by = {}
    for gi, c in cuts:
        by.setdefault(gi, []).append(c)
    out, newpos = [], []
    for gi, g in enumerate(groups):
        if gi not in by:
            out.append(g)
            continue
        cs = sorted(set(by[gi]))
        parts, prev = [], 0
        for c in cs + [g["n"]]:
            parts.append(g["cords"][prev:c])
            prev = c
        for p in parts:
            newpos.append(len(out))
            out.append(color.make_group(p))
    return out, sorted(by), newpos


def new_windows(gl, Q, H, B, rng, K, color_models, CB, Hlab):
    """Ventanas que tocan las posiciones nuevas Q, puntuadas solo en el tramo local.

    Las posiciones se agrupan en regiones separadas por al menos LMAX grupos (ninguna
    ventana toca dos regiones); cada región se puntúa con el trozo [q-LMAX+1, q+LMAX)."""
    L = color.LMAX
    m2 = len(gl)
    Q = sorted(Q)
    regions = [[Q[0]]]
    for q in Q[1:]:
        if q - regions[-1][-1] < L:
            regions[-1].append(q)
        else:
            regions.append([q])
    V = H.a.shape[0]
    out = [[np.full(V, -np.inf), np.zeros(V)] for _ in color_models]
    for reg in regions:
        lo, hi = max(0, reg[0] - L + 1), min(m2, reg[-1] + L)
        w = color.window_sums(gl[lo:hi], H, B, rng, K, color_models, CB, Hlab, cover=[q - lo for q in reg])
        for c in range(len(color_models)):
            out[c][0] = np.logaddexp(out[c][0], w.logN(c))
            out[c][1] = out[c][1] + w.Dsum()
    return [tuple(x) for x in out]


def variant_cap(m):
    """Tope de variantes según el número de grupos (declarado por tiempo de cómputo)."""
    for lim, cap in CAPS:
        if m < lim:
            return cap
    return CAPS[-1][1]


def score_record(cords, H, B, rng, K=8, color_models=("familia",), CB=None, Hlab=None, seed=0,
                 return_detail=False):
    """LR por variante del modelo (una matriz por modelo de color), con divisiones.

    Devuelve dict con 'lr' (lista por modelo de color: arreglo V o None), 'lr_base'
    (sin divisiones, para comparar) y conteos de variantes."""
    G = color.groups_of(cords)
    m = len(G)
    nc = len(color_models)
    base = {}
    for d, gl in (("fw", G), ("bw", G[::-1])):
        base[d] = color.window_sums(gl, H, B, rng, K, color_models, CB, Hlab)
    lr_base = [color.combine_directions(color.lr_from_sums(base["fw"], c), color.lr_from_sums(base["bw"], c))
               for c in range(nc)]
    sets, sampled = split_sets(G, seed, variant_cap(m))
    if m + MAX_SPLITS < 6:  # ninguna variante llega a 6 unidades
        sets = [()]
    V = H.a.shape[0]
    # acumuladores por clase: suma de exp(LR_k) (en log) y número de variantes por clase
    acc = [[np.full(V, -np.inf) for _ in range(3)] for _ in range(nc)]
    nvar = np.zeros(3, dtype=int)
    neval = np.zeros(3, dtype=int)
    for cuts in sets:
        cls = len(cuts)
        nvar[cls] += 1
        if cls == 0:
            lrs = lr_base
        else:
            G2, S, Q = apply_splits(G, cuts)
            m2 = len(G2)
            lrs_dir = {}
            for d in ("fw", "bw"):
                if d == "fw":
                    gl, Sd, Qd = G2, S, Q
                else:
                    gl, Sd, Qd = G2[::-1], [m - 1 - s for s in S], [m2 - 1 - q for q in Q]
                ext = new_windows(gl, Qd, H, B, rng, K, color_models, CB, Hlab)
                mask = base[d].span_mask(Sd)
                lrs_dir[d] = [color.lr_from_sums(base[d], c, mask, extra=ext[c]) for c in range(nc)]
            lrs = [color.combine_directions(lrs_dir["fw"][c], lrs_dir["bw"][c]) for c in range(nc)]
        if lrs[0] is None:
            continue
        neval[cls] += 1
        for c in range(nc):
            acc[c][cls] = np.logaddexp(acc[c][cls], lrs[c])
    out = []
    for c in range(nc):
        if neval.sum() == 0:
            out.append(None)
            continue
        terms = []
        for cls in range(3):
            if nvar[cls] and neval[cls]:
                # media sobre las variantes de la clase (las no evaluables cuentan como 0)
                terms.append(math.log(CLASS_W[cls]) + acc[c][cls] - math.log(nvar[cls]))
        out.append(np.logaddexp.reduce(np.stack(terms), axis=0) - LOGZ)
    res = {"lr": out, "lr_base": lr_base, "n_grupos": m, "variantes": nvar.tolist(),
           "evaluables": neval.tolist(), "muestreado": sampled}
    return res


def seed_of(key):
    return zlib.crc32(("division:" + str(key)).encode())
