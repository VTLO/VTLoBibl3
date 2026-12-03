#!/usr/bin/env python3
"""Étape 4 — Résout config/playbooks.json en listes d'identifiants (déterministe, sans IA)."""
import json, re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
E = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2])
PB = json.loads((root/"config/playbooks.json").read_text())
def match(e, w):
    for k, v in w.items():
        if k == "title_re":
            if not re.search(v, e["title"], re.I): return False
        elif e.get(k) != v: return False
    return True
res, used_all = [], set()
for pb in PB:
    used, steps = set(), []
    for st in pb["steps"]:
        ids = []
        for pk in st["picks"]:
            pool = [e for e in E if match(e, pk["where"]) and e["id"] not in used and e["id"] not in ids]
            if pk.get("diverse"):                       # une source par entreprise d'abord, puis le reste
                seen, first, rest = set(), [], []
                for e in pool: (rest if e["company"] in seen else first).append(e); seen.add(e["company"])
                pool = first + rest
            ids += [e["id"] for e in pool[:pk["limit"]]]
        used |= set(ids); steps.append({"t": st["t"], "do": st["do"], "ids": ids})
    pbr = {k: pb[k] for k in ("id","icon","title","pitch","niveau")}; pbr["steps"] = steps
    pbr["minutes"] = sum(next(e for e in E if e["id"] == i)["minutes"] for s in steps for i in s["ids"])
    pbr["total"] = sum(len(s["ids"]) for s in steps); res.append(pbr); used_all |= used
out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
for p in res: print(f"[playbooks] {p['id']:10} {p['total']:3} lectures ~{p['minutes']//60}h{p['minutes']%60:02d}  vides: {[s['t'] for s in p['steps'] if not s['ids']]}")
print(f"[playbooks] {len(res)} parcours | {len(used_all)} entrées distinctes couvertes")
