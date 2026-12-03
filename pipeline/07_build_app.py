#!/usr/bin/env python3
"""Étape 7 — Injecte la base dans app/template.html → dist/index.html (un seul fichier autonome, hors-ligne)."""
import json, sys, pathlib, hashlib, datetime, collections, base64
root = pathlib.Path(__file__).resolve().parent.parent; dist = root/"dist"
d = json.loads((dist/"vtlobibl3.json").read_text()); L = json.loads((root/"config/labels_fr.json").read_text())
src = json.loads((pathlib.Path(sys.argv[1])/".source.json").read_text())
K = {"id":"i","section":"s","level":"l","title":"t","url":"u","parent":"p","format":"f","company":"c","speaker":"sp","parts":"n","year":"y","tags":"tg","minutes":"m","topic_fr":"tp","sub_fr":"sb","role":"r"}
E = [{K[k]: e.get(k) for k in K if e.get(k) not in (None, [], "")} for e in d["entries"]]
AS = root/"app/assets"
IMG = {f.stem: "data:image/webp;base64," + base64.b64encode(f.read_bytes()).decode() for f in sorted(AS.glob("*.webp"))}
DIMS = json.loads((AS/"dims.json").read_text())
payload = {"img": IMG, "dims": DIMS, "e": E, "pb": d["playbooks"], "sec": L["sections"],
 "meta": {"source": src["zip"], "sha": src["readme_sha256"][:12], "built": datetime.date.today().isoformat(), "n": len(E),
          "companies": len({e["company"] for e in d["entries"] if e["company"]})}}
html = (root/"app/template.html").read_text(encoding="utf-8").replace("/*__DATA__*/null", json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
(dist/"index.html").write_text(html, encoding="utf-8")
print(f"[build] {len(IMG)} visuels intégrés (base64)")
print(f"[build] dist/index.html {len(html.encode())//1024} Ko, autonome, sans réseau")
