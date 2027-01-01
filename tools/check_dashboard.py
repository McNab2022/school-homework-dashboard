#!/usr/bin/env python3
"""Sanity-check index.html before pushing. Exit 1 on any problem.
- embedded DASHBOARD_DATA must parse and equal data.json
- core constants (LANG_KEY, TAB_KEY, I18N, SUBJECT_SV) must still exist
- the inline script must pass `node --check`
Sync embedded data with:  python3 tools/check_dashboard.py --sync
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
root = Path(__file__).resolve().parent.parent
html_p, data_p = root / "index.html", root / "data.json"
html, data = html_p.read_text(), json.loads(data_p.read_text())
m = "const DASHBOARD_DATA = "
s = html.find(m) + len(m)
while html[s] in " \t": s += 1
obj, n = json.JSONDecoder().raw_decode(html[s:])
if "--sync" in sys.argv and obj != data:
    html = html[:s] + json.dumps(data, ensure_ascii=False, indent=2) + html[s + n:]
    html_p.write_text(html); obj = data; print("synced embedded data")
errs = []
if obj != data: errs.append("embedded DASHBOARD_DATA differs from data.json")
for c in ["const LANG_KEY", "const TAB_KEY", "const I18N", "const SUBJECT_SV", "function loadLang"]:
    if c not in html: errs.append(f"missing: {c}")
js = re.findall(r"<script(?![^>]*src)[^>]*>(.*?)</script>", html, re.S)
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f: f.write("\n".join(js))
r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
if r.returncode: errs.append("JS syntax error: " + r.stderr.strip()[:400])
print("\n".join(errs) if errs else "dashboard OK"); sys.exit(1 if errs else 0)
