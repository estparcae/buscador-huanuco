"""Pruebas de mezcla (nivel 3).

Cada réplica mezcla las cuerdas de nivel 1 dentro de cada registro, manteniendo
juntas las características de cada cuerda (valor, color, subsidiarias). Las
posiciones conservan su grupo y su espaciado, así que el tamaño de los grupos no
cambia: solo cambia qué cuerda cae en cada lugar. A los datos reales y a cada
mezcla se les aplica la misma regla.
"""
import random


def shuffled(cords, rng):
    payload = [(c["value"], c["color"], c["subs"], c["order"], c["cord_id"]) for c in cords]
    rng.shuffle(payload)
    out = []
    for pos, (v, col, subs, order, cid) in zip(cords, payload):
        d = dict(pos)
        d.update(value=v, color=col, subs=subs, orig_order=order, cord_id=cid)
        out.append(d)
    return out


def replicate_scores(records, fn, n_rep, seed=1549):
    """Devuelve {key: [puntaje en cada réplica]}; None si la réplica no es evaluable."""
    rng = random.Random(seed)
    out = {k: [] for k in records}
    for _ in range(n_rep):
        for k, r in records.items():
            out[k].append(fn(shuffled(r["cords"], rng)))
    return out


def bh(pvals):
    """Benjamini-Hochberg: devuelve q-valores en el mismo orden."""
    n = len(pvals)
    order = sorted(range(n), key=lambda i: pvals[i])
    q = [0.0] * n
    prev = 1.0
    for rank, i in reversed(list(enumerate(order, start=1))):
        prev = min(prev, pvals[i] * n / rank)
        q[i] = prev
    return q
