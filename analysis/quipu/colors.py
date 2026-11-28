"""Códigos de color Ascher: familia, nombre y RGB (tabla okr_ascher_color_dc del OKR)."""
import csv
import re

FAMILY_NAMES = {
    "A": "blanco", "Bc": "marrón claro", "Bo": "marrón oscuro", "H": "azul",
    "G": "verde", "L": "oliva", "M": "gris", "Z": "negro", "R": "rojo",
    "N": "naranja", "Y": "amarillo", "?": "sin dato",
}

_TABLE = {}


def load_table(path):
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            code = r["AS_COLOR_CD"].strip()
            fam = r["COLOR"].strip() or "?"
            if fam == "B":
                fam = "Bc" if int(r["INTENSITY"] or 3) <= 2 else "Bo"
            _TABLE[code] = {
                "family": fam,
                "name": r["COLOR_DESCR"],
                "rgb": [float(r["R_DEC"]), float(r["G_DEC"]), float(r["B_DEC"])],
            }
    return _TABLE


CODE_RE = re.compile(r"[0-9A-Z]{1,2}")


def components(pattern):
    """'W:KB' -> ['W', 'KB']; 'MB | W' -> ['MB'] (primera expresión). Ignora rangos."""
    if not pattern:
        return []
    first = pattern.split("|")[0]
    first = re.sub(r"\([^)]*\)", "", first)
    out = []
    for tok in re.split(r"[:\-/*%\s]+", first):
        tok = tok.strip()
        if tok in _TABLE:
            out.append(tok)
        elif tok:
            # códigos pegados, p. ej. 'MBW'
            i = 0
            while i < len(tok):
                if tok[i:i + 2] in _TABLE:
                    out.append(tok[i:i + 2]); i += 2
                elif tok[i] in _TABLE:
                    out.append(tok[i]); i += 1
                else:
                    i += 1
    return out


def family(pattern):
    comps = components(pattern)
    if not comps:
        return "?"
    return _TABLE[comps[0]]["family"]


def is_mixed(pattern):
    return len(components(pattern)) > 1


def rgb(code):
    return _TABLE.get(code, {}).get("rgb", [0.5, 0.5, 0.5])


def table():
    return _TABLE


import os as _os
load_table(_os.path.join(_os.path.dirname(__file__), "..", "data", "ascher_color_dc.csv"))
