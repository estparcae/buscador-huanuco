#!/usr/bin/env python3
"""Exporta las cuerdas registradas para el visor de quipus."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3


ROOT = Path(__file__).resolve().parents[1]


def read_quipus(database):
    uri = database.expanduser().resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        connection.row_factory = sqlite3.Row
        connection.execute("BEGIN")
        quipus = {
            row["quipu_id"]: [] for row in connection.execute("SELECT quipu_id FROM quipu")
        }
        for row in connection.execute("""
            SELECT quipu_id, cord_id, recorded_order, total_value, color_pattern
            FROM cord
            ORDER BY quipu_id, recorded_order NULLS LAST, cord_id
        """):
            cord = dict(row)
            quipus.setdefault(cord.pop("quipu_id"), []).append(cord)
    return dict(sorted(quipus.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path.home() / "Downloads" / "quipus.sqlite")
    args = parser.parse_args()
    try:
        quipus = read_quipus(args.db)
        output = ROOT / "public" / "quipus.json"
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(quipus, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    except (OSError, sqlite3.Error) as error:
        parser.exit(1, f"No se pudieron exportar las cuerdas: {error}\n")


if __name__ == "__main__":
    main()
