"""Rebuild the Power BI sources and the standalone demo."""

import json

from data import ROOT, checked
from powerbi import model, report

tables = checked()
model(tables)
report()
html = (ROOT / "src/dashboard.html").read_text(encoding="utf-8")
payload = json.dumps(tables, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
(ROOT / "demo/PlantScope.html").write_text(html.replace("/*DB*/", payload), encoding="utf-8")
