import json, pathlib, unittest, sqlite3
D = pathlib.Path(__file__).resolve().parent.parent / "dist"
class T(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.d = json.loads((D/"vtlobibl3.json").read_text())
    def test_volume(s): s.assertGreaterEqual(len(s.d["entries"]), 900)
    def test_sections(s): s.assertEqual({e["section"] for e in s.d["entries"]}, {"Principle","Scalability","Availability","Stability","Performance","Intelligence","Architecture","Interview","Organization","Talk"})
    def test_parentage(s):
        ids = {e["id"] for e in s.d["entries"]}
        s.assertTrue(all(e["parent"] in ids for e in s.d["entries"] if e["parent"]))
    def test_playbooks(s): s.assertGreaterEqual(len(s.d["playbooks"]), 12)
    def test_fts(s):
        c = sqlite3.connect(D/"vtlobibl3.sqlite"); s.assertGreater(c.execute("SELECT COUNT(*) FROM entries_fts WHERE entries_fts MATCH 'kafka'").fetchone()[0], 0)
    def test_app_offline(s): s.assertNotIn("fetch(", (D/"index.html").read_text())
if __name__ == "__main__": unittest.main()
