import json, os, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import himalaya as H  # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.s = os.path.join(self.d, "a-seed")
        self.doc = {"himalaya": "1", "id": "a-seed", "name": "N", "problem": {"task": "t"}, "verify": {"design": "v"},
                    "reward": {"design": "r"}, "room": {"why": "w"}}

    def tearDown(self):
        shutil.rmtree(self.d)

    def errs(self, doc=None, render=True):
        os.makedirs(self.s, exist_ok=True)
        if render:
            H.put(self.s, doc or self.doc)
        return H.problems(self.s)[0]

    def text(self):
        return open(os.path.join(self.s, H.TEXT)).read()

    def test_examples_valid(self):
        dirs = H.seeds_in(os.path.join(HERE, "examples"))
        self.assertEqual(len(dirs), 2)
        for d in dirs:
            self.assertEqual(H.problems(d), ([], []), d)

    def test_minimal_valid_without_data_or_origin(self):
        self.assertEqual(self.errs(), [])
        self.assertNotIn("## Data", self.text())

    def test_required(self):
        for block, key in (("problem", "task"), ("verify", "design"), ("reward", "design"), ("room", "why")):
            doc = json.loads(json.dumps(self.doc)); doc[block][key] = ""
            self.assertTrue(any(f"missing {block}.{key}" in e for e in self.errs(doc)), (block, key))
        doc = json.loads(json.dumps(self.doc)); del doc["verify"]
        self.assertTrue(any("missing block verify" in e for e in self.errs(doc)))

    def test_free_keys_and_blocks_allowed_and_rendered(self):
        self.doc["reward"]["anything"] = "kept"; self.doc["periods"] = {"later": "2026"}; self.doc["note"] = "free text"
        self.assertEqual(self.errs(), [])
        t = self.text()
        self.assertIn("**anything.** kept", t); self.assertIn("## periods", t); self.assertIn("**later.** 2026", t)
        self.assertIn("## note", t)

    def test_type(self):
        self.doc["data"] = {"gb": "many"}
        self.assertTrue(any("data.gb" in e for e in self.errs()))

    def test_id_is_folder(self):
        self.doc["id"] = "other"
        self.assertTrue(any("folder" in e for e in self.errs()))

    def test_stale_text(self):
        self.errs()
        self.doc["name"] = "changed"
        json.dump(self.doc, open(os.path.join(self.s, H.SEED), "w"))
        self.assertTrue(any("differs" in e for e in self.errs(render=False)))

    def test_inside(self):
        open(os.path.join(self.d, H.INSIDE_FILE), "w").write("# vendors\n\\bacme\\b\n")
        for block in ("data", "room", "periods"):               # known, required and free blocks are all open
            doc = json.loads(json.dumps(self.doc)); doc.setdefault(block, {})["x"] = "bars from Acme"
            self.assertTrue(any("must stay inside" in e for e in self.errs(doc)), block)
        for block in ("private", "origin"):
            doc = json.loads(json.dumps(self.doc)); doc[block] = {"plan": "from Acme"}
            self.assertEqual(self.errs(doc), [], block)

    def test_home_path_always_inside(self):
        self.doc["problem"]["description"] = "see /Users/someone/notes"
        self.assertTrue(any("must stay inside" in e for e in self.errs()))

    def test_private_last(self):
        self.doc["private"] = {"plan": "p"}; self.doc["periods"] = {"later": "x"}
        self.errs()
        t = self.text()
        self.assertLess(t.index("## periods"), t.index("## Private"))


if __name__ == "__main__":
    unittest.main()
