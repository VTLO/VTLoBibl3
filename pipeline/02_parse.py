#!/usr/bin/env python3
"""Étape 2 — Parse le README awesome-scalability en entrées structurées (JSON brut)."""
import re, json, sys, pathlib
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
SECTIONS = ["Principle","Scalability","Availability","Stability","Performance","Intelligence","Architecture","Interview","Organization","Talk"]
LINK = re.compile(r'^\[(.+?)\]\((https?://[^\s)]+(?:\([^)]*\)[^\s)]*)*)\)\s*$')
entries, section, parent, n = [], None, None, 0
for raw in src.read_text(encoding="utf-8").splitlines():
    h = re.match(r'^##\s+(.+?)\s*$', raw)
    if h:
        section = h.group(1) if h.group(1) in SECTIONS else None; parent = None; continue
    if not section: continue
    m = re.match(r'^(\s*)[\*\-]\s+(.*\S)\s*$', raw)
    if not m: continue
    indent = len(m.group(1).replace("\t", "    ")); level = 0 if indent == 0 else (1 if indent <= 4 else 2)
    l = LINK.match(m.group(2))
    if not l: continue
    title, url = l.group(1).strip(), l.group(2).strip()
    n += 1; e = dict(id=n, section=section, level=level, title=title, url=url, parent=None)
    if level == 0: parent = {0: n}; 
    if level >= 1 and parent: e["parent"] = parent.get(0) if level == 1 else parent.get(1, parent.get(0))
    if level == 1 and parent: parent[1] = n
    entries.append(e)
out.write_text(json.dumps(entries, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[parse] {len(entries)} entrées -> {out}")
