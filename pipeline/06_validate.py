#!/usr/bin/env python3
"""Étape 6 — Contrôles qualité bloquants. Échec = code retour 1."""
import json, re, sys, pathlib, sqlite3
root = pathlib.Path(__file__).resolve().parent.parent; dist = root/"dist"
d = json.loads((dist/"vtlobibl3.json").read_text()); E, PB = d["entries"], d["playbooks"]
L = json.loads((root/"config/labels_fr.json").read_text())
readme = (pathlib.Path(sys.argv[1])/"README.md").read_text()
errs, warns = [], []
ids = [e["id"] for e in E]
if len(ids) != len(set(ids)): errs.append("identifiants dupliqués")
if len(E) < 900: errs.append(f"trop peu d'entrées ({len(E)}) — le parseur a-t-il cassé ?")
for e in E:
    if not re.match(r"^https?://", e["url"]): errs.append(f"URL invalide #{e['id']}")
    if e["url"].count("(") > e["url"].count(")") + 0 and not e["url"].endswith(")"): warns.append(f"parenthèse non fermée #{e['id']}")
    if e["topic"] and e["topic"] not in L["topics"] and e["role"] != "standalone" and e["topic"] != "Études de cas": warns.append(f"libellé FR manquant: {e['topic']}")
    if e["section"] not in L["sections"]: errs.append(f"rubrique inconnue {e['section']}")
srcs = set(re.findall(r"\]\((https?://[^\s)]+)", readme)); got = {e["url"] for e in E}
miss = [u for u in srcs if not any(g.startswith(u) for g in got)]
if len(miss) > 6: errs.append(f"{len(miss)} liens du README absents de la base")
for p in PB:
    for s in p["steps"]:
        if not s["ids"]: errs.append(f"étape vide: {p['id']}/{s['t']}")
        for i in s["ids"]:
            if i not in ids: errs.append(f"parcours {p['id']} → id inconnu {i}")
app = (dist/"index.html").read_text(encoding="utf-8") if (dist/"index.html").exists() else ""
if app:
    if re.search(r"fetch\(|XMLHttpRequest|WebSocket|navigator\.sendBeacon", app): errs.append("l'app contient un appel réseau")
    if "__DATA__" in app: errs.append("données non injectées")
    if len(app.encode()) > 6_000_000: warns.append("app > 6 Mo")
    have = set(re.findall(r'"([a-z]+)":"data:image/webp;base64,', app)); need = set(re.findall(r"var\(--i-([a-z]+)\)", app)) | set(re.findall(r"tl_img\('([a-z]+)'", app))
    if need - have: errs.append(f"visuels manquants: {sorted(need-have)}")
    if len(have) < 15: errs.append(f"{len(have)}/15 visuels intégrés")
c = sqlite3.connect(dist/"vtlobibl3.sqlite")
if c.execute("SELECT COUNT(*) FROM entries").fetchone()[0] != len(E): errs.append("SQLite ≠ JSON")
print(f"[validate] {len(E)} entrées, {len(PB)} parcours, {len(miss)} lien(s) du README exclus (promo/auto-liens)")
for w in warns: print("  ⚠", w)
for e in errs: print("  ✗", e)
sys.exit(1 if errs else 0)
