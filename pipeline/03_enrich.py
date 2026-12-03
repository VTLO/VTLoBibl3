#!/usr/bin/env python3
"""Étape 3 — Enrichit : libellés FR, entreprise, orateur, format, tags, niveau, durée estimée."""
import json, re, sys, pathlib, collections
root = pathlib.Path(__file__).resolve().parent.parent
raw = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2])
L = json.loads((root/"config/labels_fr.json").read_text()); T = json.loads((root/"config/tags.json").read_text())
VIDEO = ("youtube.com","youtu.be","vimeo.com","atscaleconference.com","infoq.com/presentations","salesforce.com/video","usenix.org/conference")
def fmt(url):
    u = url.lower()
    if u.endswith(".pdf"): return "pdf"
    if any(v in u for v in VIDEO): return "video"
    return "article"
COMP = re.compile(r"\b(?:at|@)\s+([A-Za-z0-9][\w.&'’ \-]{1,40}?)\s*$")
NORM = {"Github":"GitHub","Google Scale":"Google","Youtube":"YouTube","Ebay":"eBay"}
def company(title):
    t = re.sub(r"\s*\(.*?\)\s*$", "", title)
    t = t.split(" - ")[-1] if " - " in title and False else t
    m = COMP.search(t)
    if not m: return None
    c = m.group(1).strip(); c = re.sub(r"\s+Scale$","",c) if c.startswith("Google") else c
    return NORM.get(c, c)
def speaker(title):
    if " - " not in title: return None
    a, b = title.rsplit(" - ", 1); return b.strip()
byid = {e["id"]: e for e in raw}
for e in raw:
    t = e["title"]; tl = " " + t.lower() + " "
    e["format"] = fmt(e["url"])
    e["company"] = company(t.split(" - ")[0] if e["section"] == "Talk" else t)
    e["company"] = NORM.get(e["company"], e["company"])
    if e["section"] == "Talk":
        e["speaker"] = speaker(t); e["title_clean"] = t.rsplit(" - ", 1)[0].strip()
        if not e["company"]:
            m = re.search(r"\bat ([A-Z][\w.& ]+?)\s*$", e["speaker"] or ""); e["company"] = NORM.get(m.group(1).strip(), m.group(1).strip()) if m else None
    else: e["title_clean"] = t
    pm = re.search(r"\((\d+) parts?\)", t); e["parts"] = int(pm.group(1)) if pm else 1
    ym = re.search(r"/(20[0-2]\d)[/\-]", e["url"]); e["year"] = int(ym.group(1)) if ym else None
    e["tags"] = sorted({k for k, ws in T.items() for w in ws if w in tl})
    e["minutes"] = (45 if e["format"] == "video" else 12 if e["format"] == "pdf" else 8) * (e["parts"] if e["format"] == "article" else 1)
    r = e
    while r["parent"]: r = byid[r["parent"]]
    p = r; e["sub"] = byid[e["parent"]]["title"] if e["parent"] and byid[e["parent"]]["level"] == 1 else None; e["topic"] = (p["title"]) if e["section"] not in ("Principle","Architecture","Organization","Talk") else None
    e["topic_fr"] = L["topics"].get(e["topic"], e["topic"]) if e["topic"] else None
    e["sub_fr"] = L["topics"].get(e["sub"], e["sub"]) if e.get("sub") else None
    if e["level"] == 0 and any(x["parent"] == e["id"] for x in raw): e["role"] = "reference"   # lecture-clé du thème
    elif e["level"] == 0: e["role"] = "standalone"
    else: e["role"] = "cas"
    e["section_fr"] = L["sections"][e["section"]]["fr"]
    if e["role"] == "standalone" and e["section"] in ("Availability","Stability","Performance","Intelligence"):
        e["topic"] = "Études de cas"; e["topic_fr"] = "Études de cas — " + e["section_fr"].lower()
    e["search"] = re.sub(r"\s+", " ", " ".join(filter(None, [t, e["topic"], e["topic_fr"], e["section_fr"], e["company"], " ".join(e["tags"])]))).lower()
pathlib.Path(out).write_text(json.dumps(raw, ensure_ascii=False, indent=1))
c = collections.Counter(e["company"] for e in raw if e["company"])
print(f"[enrich] {len(raw)} entrées | {len(c)} entreprises | top: {c.most_common(8)}")
print("[enrich] formats:", collections.Counter(e['format'] for e in raw), "| tags:", sum(1 for e in raw if e['tags']))
