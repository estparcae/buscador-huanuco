"""Firma del modelo de Huánuco y su búsqueda en un registro.

La firma se mide sobre una ventana de grupos contiguos (okr_group_id) del registro,
con cada grupo del modelo asignado a un grupo del registro. Hay dos disposiciones:

  modelo:     [1 2][3 4] (otros 0-3 grupos) [6][7]   -> como la ficha QU1001
  contigua:   [1 2 6][3 4 7]                          -> dos bloques contiguos

Componentes (todos entre 0 y 1):
  estructura  proporciones de las sumas de grupo frente a 800:700:800:580:500:500,
              tamaño de los grupos, cierres de una cuerda con valores iguales, valores exactos
  patrones    pares iguales, series de tres colores, alternancia a-b-a-b, números redondos,
              subsidiarias pequeñas, cuerdas de color mezclado en los extremos
  color       qué grupos comparten color dominante y cuáles contrastan (relacional: no supone
              que un color equivale a un servicio)

Un valor vacío no es cero: una ventana con un grupo sin suma completa no se evalúa.
"""
from collections import Counter

from . import colors, huanuco

ROLES = huanuco.SUM_GROUPS                     # [1, 2, 3, 4, 6, 7]
M_SUM = huanuco.group_sums()
M_SIZE = huanuco.group_sizes()
M_TOTAL = sum(M_SUM[r] for r in ROLES)         # 3880
W_STRUCT, W_PATTERN, W_COLOR = 0.5, 0.25, 0.25
W_PROPORTION, W_SIZE, W_CLOSERS, W_EXACT = 0.55, 0.15, 0.2, 0.1


def groups_of(cords):
    out = []
    for i, c in enumerate(cords):
        if out and out[-1]["gid"] == c["group"]:
            g = out[-1]
        else:
            g = {"gid": c["group"], "start": i, "cords": []}
            out.append(g)
        g["cords"].append(c)
        g["end"] = i
    for g in out:
        vals = [c["value"] for c in g["cords"]]
        g["n"] = len(vals)
        g["missing"] = sum(v is None for v in vals)
        g["sum"] = None if g["missing"] else sum(vals)
        fams = [colors.family(c["color"]) for c in g["cords"]]
        g["fams"] = fams
        g["dom"] = Counter(fams).most_common(1)[0][0] if fams else "?"
        g["homog"] = Counter(fams).most_common(1)[0][1] / len(fams) if fams else 0
    return out


def windows(groups):
    """Genera asignaciones {rol: índice de grupo} y la disposición."""
    m = len(groups)
    for i in range(m):
        # disposición del modelo: 1,2,3,4, otros (0-3), 6,7
        for k in range(4):
            j = i + 4 + k
            if j + 1 < m:
                yield "modelo", {1: i, 2: i + 1, 3: i + 2, 4: i + 3, 6: j, 7: j + 1}, list(range(i + 4, j))
        # dos bloques contiguos: 1,2,6 | 3,4,7
        if i + 5 < m:
            yield "contigua", {1: i, 2: i + 1, 6: i + 2, 3: i + 3, 4: i + 4, 7: i + 5}, []


def _span(groups, assign, others):
    idx = sorted(list(assign.values()) + others)
    return groups[idx[0]]["start"], groups[idx[-1]]["end"]


def pattern_features(cords, groups, assign):
    vals = [c["value"] for c in cords]
    cols = [c["color"] or "" for c in cords]
    n = len(cords)
    pairs = [(a, b) for a, b in zip(vals, vals[1:]) if a is not None and b is not None]
    f_pairs = sum(a == b and a > 0 for a, b in pairs) / len(pairs) if pairs else 0
    in_run3 = [False] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and cols[j + 1] == cols[i] and cols[i]:
            j += 1
        if j - i + 1 >= 3:
            for t in range(i, j + 1):
                in_run3[t] = True
        i = j + 1
    f_run3 = sum(in_run3) / n if n else 0
    alts = 0
    for t in range(n - 3):
        a, b, c, d = vals[t:t + 4]
        if None not in (a, b, c, d) and a == c and b == d and a != b:
            alts += 1
    f_alt = min(1.0, alts / max(1, n - 3) * 10)
    nz = [v for v in vals if v is not None and v >= 10]
    f_round = sum(v % 10 == 0 for v in nz) / len(nz) if nz else 0
    small_sub = 0
    for c in cords:
        if c["value"] and any(s["value"] is not None and 0 < s["value"] <= 0.2 * c["value"] for s in c["subs"]):
            small_sub += 1
    f_sub = min(1.0, small_sub / max(1, n) * 13)
    g1, g7 = groups[assign[1]], groups[assign[7]]
    f_mixed = 0.5 * any(colors.is_mixed(c["color"]) for c in g1["cords"]) + \
        0.5 * any(colors.is_mixed(c["color"]) for c in g7["cords"])
    return {"pares": f_pairs, "series3": f_run3, "alternancia": f_alt, "redondos": f_round,
            "subsidiarias": f_sub, "mezcla_extremos": f_mixed}


def color_relations(groups, assign):
    rel = {}
    for a in ROLES:
        for b in ROLES:
            if a < b:
                rel[(a, b)] = groups[assign[a]]["dom"] == groups[assign[b]]["dom"]
    return rel


def _model_reference():
    rec = huanuco.as_record()
    groups = groups_of(rec["cords"])
    gi = {g["gid"]: i for i, g in enumerate(groups)}
    assign = {r: gi[r] for r in ROLES}
    lo, hi = groups[gi[1]]["start"], groups[gi[7]]["end"]
    feats = pattern_features(rec["cords"][lo:hi + 1], groups, assign)
    rels = color_relations(groups, assign)
    homog = sum(groups[assign[r]]["homog"] for r in ROLES) / len(ROLES)
    return feats, rels, homog


M_FEATS, M_RELS, M_HOMOG = _model_reference()


def set_model_sums(sums):
    """Cambia las sumas de grupo del modelo (para modelos de control). Devuelve las anteriores."""
    global M_SUM, M_TOTAL
    old = dict(M_SUM)
    M_SUM = dict(sums)
    M_TOTAL = sum(M_SUM[r] for r in ROLES)
    return old


def score_window(cords, groups, layout, assign, others):
    sums = {r: groups[assign[r]]["sum"] for r in ROLES}
    if any(s is None for s in sums.values()):
        return None
    total = sum(sums.values())
    if total <= 0:
        return None
    prop_err = {r: sums[r] / total - M_SUM[r] / M_TOTAL for r in ROLES}
    prop = 1 - 0.5 * sum(abs(e) for e in prop_err.values())
    sizes = {r: groups[assign[r]]["n"] for r in ROLES}
    ntot = sum(sizes.values())
    msz = sum(M_SIZE[r] for r in ROLES)
    size = 1 - 0.5 * sum(abs(sizes[r] / ntot - M_SIZE[r] / msz) for r in ROLES)
    closers = 0.25 * (sizes[6] == 1) + 0.25 * (sizes[7] == 1) + 0.5 * (sums[6] == sums[7] and sums[6] > 0)
    exact = sum(sums[r] == M_SUM[r] for r in ROLES) / len(ROLES)
    s_struct = W_PROPORTION * prop + W_SIZE * size + W_CLOSERS * closers + W_EXACT * exact

    lo, hi = _span(groups, assign, others)
    feats = pattern_features(cords[lo:hi + 1], groups, assign)
    s_pattern = 1 - sum(abs(feats[k] - M_FEATS[k]) for k in M_FEATS) / len(M_FEATS)

    rels = color_relations(groups, assign)
    agree = sum(rels[k] == M_RELS[k] for k in M_RELS) / len(M_RELS)
    homog = sum(groups[assign[r]]["homog"] for r in ROLES) / len(ROLES)
    s_color = 0.7 * agree + 0.3 * (1 - abs(homog - M_HOMOG))

    score = W_STRUCT * s_struct + W_PATTERN * s_pattern + W_COLOR * s_color
    est = sums[1] + sums[2] + sums[6]
    loc = sums[3] + sums[4] + sums[7]
    return {
        "score": score, "estructura": s_struct, "patrones": s_pattern, "color": s_color,
        "proporcion": prop, "tamanos": size, "cierres": closers, "exactos": exact,
        "layout": layout, "assign": assign, "others": others, "span": [lo, hi],
        "sums": sums, "sizes": sizes, "prop_err": prop_err, "feats": feats,
        "color_agree": agree, "estatal": est, "local": loc,
        "balance": est / (est + loc),
    }


def best_match(cords):
    """Mejor ventana del registro. Devuelve (mejor, n_ventanas_evaluadas, n_incompletas)."""
    groups = groups_of(cords)
    best, ok, inc = None, 0, 0
    for layout, assign, others in windows(groups):
        r = score_window(cords, groups, layout, assign, others)
        if r is None:
            inc += 1
            continue
        ok += 1
        if best is None or r["score"] > best["score"]:
            best = r
    if best is not None:
        best["groups"] = groups
    return best, ok, inc


def categories(best, tol=0.05):
    """Qué categorías de servicio del modelo coinciden en la mejor ventana."""
    out = []
    groups = best["groups"]
    for r in ROLES:
        g = groups[best["assign"][r]]
        err = best["prop_err"][r]
        bloque, nombre = huanuco.GROUPS[r]
        out.append({
            "grupo_modelo": r, "bloque": bloque, "categoria": nombre,
            "cuerdas": [c["order"] for c in g["cords"]],
            "n": g["n"], "n_modelo": M_SIZE[r],
            "suma": g["sum"], "suma_modelo": M_SUM[r],
            "proporcion": g["sum"] / sum(best["sums"].values()),
            "proporcion_modelo": M_SUM[r] / M_TOTAL,
            "color_dominante": colors.FAMILY_NAMES.get(g["dom"], g["dom"]),
            "coincide": abs(err) <= tol,
        })
    return out
