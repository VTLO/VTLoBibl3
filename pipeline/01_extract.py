#!/usr/bin/env python3
"""Étape 1 — Extrait le zip source (zip-slip protégé) et vérifie la présence du README + LICENSE."""
import zipfile, sys, pathlib, hashlib, json
zp, dest = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); dest.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(zp) as z:
    for m in z.infolist():
        t = (dest / m.filename).resolve()
        if not str(t).startswith(str(dest.resolve())): sys.exit(f"[extract] chemin refusé: {m.filename}")
    z.extractall(dest)
for need in ("README.md", "LICENSE"):
    if not (dest / need).exists(): sys.exit(f"[extract] fichier manquant: {need}")
h = hashlib.sha256((dest / "README.md").read_bytes()).hexdigest()
(dest / ".source.json").write_text(json.dumps({"zip": zp.name, "readme_sha256": h}))
print(f"[extract] OK -> {dest} | README sha256={h[:12]}")
