"""Empaqueta la compilación de Vite y el JSON en una demo que abre sin servidor."""
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def inline_asset(match, tag):
    asset = DIST / match[1].lstrip("/")
    content = asset.read_text(encoding="utf-8")
    escaped = re.sub(rf"</{tag}", lambda closing: r"<\/" + closing[0][2:], content, flags=re.I)
    return f"<{tag}>{escaped}</{tag}>"


page = (DIST / "index.html").read_text(encoding="utf-8")
script_pattern = r'<script type="module"[^>]* src="([^"]+)"></script>'
bundle = re.search(script_pattern, page)
if bundle is None:
    raise RuntimeError("No se encontró el bundle de Vite")
page = re.sub(script_pattern, "", page)
page = re.sub(r'<link rel="stylesheet"[^>]* href="([^"]+)">',
              lambda match: inline_asset(match, "style"), page)
results = (DIST / "quipus.json").read_text(encoding="utf-8").replace("<", r"\u003c")
data = f'<script type="application/json" id="embedded-quipus">{results}</script>'
page = page.replace('<div id="root"></div>', f'<div id="root"></div>\n{data}')
page = page.replace("</body>", f'{inline_asset(bundle, "script")}\n  </body>')
(DIST / "visor-quipus.html").write_text(page, encoding="utf-8")
