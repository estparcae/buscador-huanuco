"""H23 · Nulo específico de Huánuco (modelos de control por registro).

Criterio (declarado antes de correr, STATE.md iter 2 01:08):
  Para cada registro evaluable se compara su mejor puntaje con el modelo Huánuco
  (sumas 800:700:800:580:500:500) con su mejor puntaje bajo N = 200 modelos de control:
    - 100 permutaciones distintas de las 6 sumas de grupo (sin la identidad), semilla 2301;
    - 100 sumas sorteadas de una Dirichlet(1,…,1) sobre 6 grupos, escaladas a 3880 y
      redondeadas al entero (semilla 2302).
  Solo cambian las sumas (como signature.set_model_sums): patrones y color quedan iguales.
  p_esp = (1 + #controles con puntaje >= Huánuco) / (1 + N).
  Huánuco es «específico» para un registro si p_esp < 0,05.
  Global: cuántos registros tienen p_esp < 0,05 frente al 5 % esperado (binomial de una cola).
Variantes: (a) nivel 1 de la línea base; (b) sin T, TPA, M, K, PA, X, A–F (versión de F2).
Para el top 10 de cada variante (mezcla dentro del registro, 200 réplicas, semilla 1549,
como explore/h02_sin_no_colgantes.py) se reporta su p_esp.

Implementación: el puntaje de una ventana es
  0,5·(0,55·prop + 0,15·tamaños + 0,2·cierres + 0,1·exactos) + 0,25·patrones + 0,25·color
y solo prop y exactos dependen de las sumas del modelo. Se precalcula por ventana la parte
fija y las sumas del registro una vez, y cada modelo se re-puntúa en aritmética simple.
Se verifica contra signature.best_match (Huánuco y 3 controles vía set_model_sums).

Uso: python3 explore/h23_nulo_especifico.py --data <corpus>   (raíz del repo open-quipu/quipus)
"""
import argparse
import itertools
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quipu import load, null, signature  # noqa: E402

EXCL = {"T", "TPA", "M", "K", "PA", "X", "A", "B", "C", "D", "E", "F"}
ROLES = signature.ROLES
HUANUCO = dict(signature.M_SUM)
N_PERM, N_DIR = 100, 100
SEED_PERM, SEED_DIR, SEED_SHUF = 2301, 2302, 1549
ALPHA = 0.05


def control_models():
    base = [HUANUCO[r] for r in ROLES]
    perms = sorted(set(itertools.permutations(base)) - {tuple(base)})
    rng = random.Random(SEED_PERM)
    rng.shuffle(perms)
    models = [("perm", dict(zip(ROLES, p))) for p in perms[:N_PERM]]
    rng = random.Random(SEED_DIR)
    total = sum(base)
    for _ in range(N_DIR):
        g = [rng.gammavariate(1.0, 1.0) for _ in ROLES]
        s = sum(g)
        models.append(("dirichlet", {r: round(total * x / s) for r, x in zip(ROLES, g)}))
    return models, len(perms)


def precompute(cords):
    """Lista de ventanas completas: (parte fija, sumas por rol, total). Usa signature tal cual."""
    groups = signature.groups_of(cords)
    out = []
    for layout, assign, others in signature.windows(groups):
        r = signature.score_window(cords, groups, layout, assign, others)
        if r is None:
            continue
        fixed = r["score"] - 0.5 * (0.55 * r["proporcion"] + 0.1 * r["exactos"])
        sums = [r["sums"][x] for x in ROLES]
        out.append((fixed, sums, sum(sums)))
    return out


def best_under(wins, model):
    m = [model[r] for r in ROLES]
    mt = sum(m)
    mp = [v / mt for v in m]
    best = None
    for fixed, sums, tot in wins:
        prop = 1 - 0.5 * sum(abs(s / tot - q) for s, q in zip(sums, mp))
        exact = sum(s == v for s, v in zip(sums, m)) / 6
        sc = fixed + 0.5 * (0.55 * prop + 0.1 * exact)
        if best is None or sc > best:
            best = sc
    return best


def binom_sf(k, n, p):
    """P(X >= k) para X ~ Bin(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def within_p(records, ev, real, reps=200):
    fn = lambda cords: (signature.best_match(cords)[0] or {}).get("score")
    rp = null.replicate_scores({k: records[k] for k in ev}, fn, reps, seed=SEED_SHUF)
    return {k: (1 + sum(1 for s in rp[k] if s is not None and s >= real[k])) / (1 + reps) for k in ev}


def run(records, models, label, verify=False):
    t = time.time()
    wins = {k: precompute(r["cords"]) for k, r in records.items()}
    ev = [k for k in records if wins[k]]
    no_ev = len(records) - len(ev)
    hu = {k: best_under(wins[k], HUANUCO) for k in ev}

    if verify:
        bad = 0
        for k in ev:
            b = signature.best_match(records[k]["cords"])[0]
            bad += abs(b["score"] - hu[k]) > 1e-9
        rng = random.Random(9)
        for _, m in rng.sample(models, 3):
            old = signature.set_model_sums(m)
            for k in ev[:40]:
                b = signature.best_match(records[k]["cords"])[0]
                bad += abs(b["score"] - best_under(wins[k], m)) > 1e-9
            signature.set_model_sums(old)
        print(f"[{label}] verificación contra signature.best_match: {bad} discrepancias")

    pesp, pperm, pdir, rank = {}, {}, {}, {}
    for k in ev:
        cs = [(kind, best_under(wins[k], m)) for kind, m in models]
        ge = [kind for kind, s in cs if s >= hu[k] - 1e-12]
        pesp[k] = (1 + len(ge)) / (1 + len(cs))
        pperm[k] = (1 + ge.count("perm")) / (1 + N_PERM)
        pdir[k] = (1 + ge.count("dirichlet")) / (1 + N_DIR)
        rank[k] = 1 + len(ge)
    print(f"[{label}] registros {len(records)} · evaluables {len(ev)} · no evaluados {no_ev} · "
          f"{time.time() - t:.0f} s")

    n_sig = sum(pesp[k] < ALPHA for k in ev)
    exp = ALPHA * len(ev)
    # nivel exacto alcanzable: p_esp < 0,05  <=>  #ge <= 9  -> P = 10/201 bajo intercambiabilidad
    lvl = sum(1 for g in range(len(models) + 1) if (1 + g) / (1 + len(models)) < ALPHA) / (1 + len(models))
    print(f"[{label}] p_esp < 0,05: {n_sig} de {len(ev)} (esperado {exp:.1f}); "
          f"binomial P(X>={n_sig}) p=0,05: {binom_sf(n_sig, len(ev), ALPHA):.3g}; "
          f"con nivel exacto {lvl:.4f}: {binom_sf(n_sig, len(ev), lvl):.3g}")
    n_perm = sum(pperm[k] < ALPHA for k in ev)
    n_dir = sum(pdir[k] < ALPHA for k in ev)
    print(f"[{label}] por familia: permutadas p<0,05 en {n_perm}; Dirichlet p<0,05 en {n_dir}")
    # rango medio de Huánuco entre controles (1 = Huánuco el mejor)
    q = sorted(pesp[k] for k in ev)
    print(f"[{label}] p_esp mediana {q[len(q) // 2]:.3f}; registros donde Huánuco supera a todos los "
          f"controles: {sum(rank[k] == 1 for k in ev)}; donde queda en la mitad inferior: "
          f"{sum(pesp[k] > 0.5 for k in ev)}")
    return ev, hu, pesp, pperm, pdir


def report(records, ev, hu, pesp, pperm, pdir, label, reps):
    kh = {k: records[k]["kh"] for k in records}
    t = time.time()
    pw = within_p(records, ev, hu, reps)
    print(f"[{label}] mezcla dentro del registro ({reps} réplicas) en {time.time() - t:.0f} s; "
          f"p<0,05: {sum(pw[k] < ALPHA for k in ev)}")
    sig = sorted([k for k in ev if pesp[k] < ALPHA], key=lambda k: -hu[k])
    print(f"\n[{label}] registros con p_esp < 0,05 ({len(sig)}):")
    for k in sig:
        print(f"   {kh[k]} ({k}) Huánuco {hu[k]:.4f} · p_esp {pesp[k]:.4f} (perm {pperm[k]:.3f}, "
              f"Dirichlet {pdir[k]:.3f}) · p mezcla {pw[k]:.3f}")
    raw = sorted(ev, key=lambda k: (-hu[k], pw[k]))
    ranked = [k for k in raw if pw[k] < ALPHA] + [k for k in raw if pw[k] >= ALPHA]
    print(f"\n[{label}] top 10 (mezcla p<0,05 primero, por puntaje) y su p_esp:")
    for i, k in enumerate(ranked[:10], 1):
        print(f"  {i:2d}. {kh[k]} ({k}) Huánuco {hu[k]:.4f} · p mezcla {pw[k]:.3f} · p_esp {pesp[k]:.4f} "
              f"(perm {pperm[k]:.3f}, Dirichlet {pdir[k]:.3f}) {'ESPECÍFICO' if pesp[k] < ALPHA else ''}")
    both = [k for k in ev if pw[k] < ALPHA and pesp[k] < ALPHA]
    print(f"[{label}] p mezcla < 0,05 Y p_esp < 0,05: {len(both)} {[kh[k] for k in both]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reps", type=int, default=200, help="réplicas de la mezcla dentro del registro")
    a = ap.parse_args()
    db = os.path.join(a.data, "medium/quipus.sqlite")
    base, _ = load.load(db)
    models, n_distinct = control_models()
    print(f"modelos de control: {N_PERM} permutaciones (de {n_distinct} distintas sin identidad, "
          f"semilla {SEED_PERM}) + {N_DIR} Dirichlet(1) escaladas a 3880 y redondeadas (semilla {SEED_DIR})")
    filt = {}
    for k, r in base.items():
        cs = [c for c in r["cords"] if c["classification"] not in EXCL]
        if cs:
            filt[k] = dict(r, cords=cs)
    print(f"registros: línea base {len(base)}; sin no colgantes {len(filt)} "
          f"({len(base) - len(filt)} quedan sin cuerdas de nivel 1)\n")
    for label, recs, ver in (("a · línea base", base, True), ("b · sin no colgantes", filt, False)):
        ev, hu, pesp, pperm, pdir = run(recs, models, label, verify=ver)
        report(recs, ev, hu, pesp, pperm, pdir, label, a.reps)
        print()


if __name__ == "__main__":
    main()
