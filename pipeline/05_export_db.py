#!/usr/bin/env python3
"""Étape 5 — Exporte VTLoBibl3 : JSON (app), CSV (tableur) et SQLite + recherche plein texte FTS5."""
import json, csv, sqlite3, sys, pathlib
E = json.loads(pathlib.Path(sys.argv[1]).read_text()); PB = json.loads(pathlib.Path(sys.argv[2]).read_text()); dist = pathlib.Path(sys.argv[3]); dist.mkdir(exist_ok=True)
(dist/"vtlobibl3.json").write_text(json.dumps({"entries": E, "playbooks": PB}, ensure_ascii=False))
cols = ["id","section","section_fr","topic","topic_fr","sub","role","level","title","company","speaker","format","parts","minutes","year","tags","url"]
with open(dist/"vtlobibl3.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";"); w.writerow(cols)
    for e in E: w.writerow([("|".join(e[c]) if c == "tags" else e.get(c)) or "" for c in cols])
db = dist/"vtlobibl3.sqlite"; db.unlink(missing_ok=True); c = sqlite3.connect(db)
c.executescript("""
CREATE TABLE entries(id INTEGER PRIMARY KEY, section TEXT, section_fr TEXT, topic TEXT, topic_fr TEXT, sub TEXT, role TEXT, level INT,
  title TEXT, company TEXT, speaker TEXT, format TEXT, parts INT, minutes INT, year INT, tags TEXT, url TEXT, parent INT);
CREATE TABLE playbooks(id TEXT PRIMARY KEY, title TEXT, pitch TEXT, niveau TEXT, minutes INT, total INT);
CREATE TABLE playbook_items(playbook TEXT, step INT, step_title TEXT, step_do TEXT, pos INT, entry_id INT REFERENCES entries(id));
CREATE VIRTUAL TABLE entries_fts USING fts5(title, topic_fr, company, tags, content='entries_text', tokenize='unicode61 remove_diacritics 2');
CREATE TABLE entries_text(rowid INTEGER PRIMARY KEY, title TEXT, topic_fr TEXT, company TEXT, tags TEXT);
CREATE VIEW v_topics AS SELECT section_fr, topic_fr, COUNT(*) lectures, SUM(minutes) minutes FROM entries WHERE topic_fr IS NOT NULL GROUP BY 1,2 ORDER BY lectures DESC;
CREATE VIEW v_companies AS SELECT company, COUNT(*) lectures, COUNT(DISTINCT topic_fr) themes FROM entries WHERE company IS NOT NULL GROUP BY 1 ORDER BY lectures DESC;
""")
for e in E:
    c.execute("INSERT INTO entries VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (e["id"],e["section"],e["section_fr"],e["topic"],e["topic_fr"],e.get("sub"),e["role"],e["level"],e["title"],e["company"],e.get("speaker"),e["format"],e["parts"],e["minutes"],e["year"],"|".join(e["tags"]),e["url"],e["parent"]))
    c.execute("INSERT INTO entries_text VALUES(?,?,?,?,?)", (e["id"],e["title"],e["topic_fr"],e["company"]," ".join(e["tags"])))
c.execute("INSERT INTO entries_fts(entries_fts) VALUES('rebuild')")
for p in PB:
    c.execute("INSERT INTO playbooks VALUES(?,?,?,?,?,?)", (p["id"],p["title"],p["pitch"],p["niveau"],p["minutes"],p["total"]))
    for i, s in enumerate(p["steps"]):
        for j, eid in enumerate(s["ids"]): c.execute("INSERT INTO playbook_items VALUES(?,?,?,?,?,?)", (p["id"],i,s["t"],s["do"],j,eid))
c.commit(); n = c.execute("SELECT COUNT(*) FROM entries_fts WHERE entries_fts MATCH 'cache'").fetchone()[0]; c.close()
print(f"[export] json+csv+sqlite -> {dist} | test FTS 'cache' = {n} résultats")
