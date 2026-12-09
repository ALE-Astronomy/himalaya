import json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import camps as K  # noqa: E402


def write(p, text="x\n"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.a = os.path.join(self.d, "ascent")
        b = os.path.join(self.a, "base-camp")
        write(os.path.join(b, "task", "task.toml")); write(os.path.join(b, "task", "instruction.md"))
        write(os.path.join(b, "solutions", "one", "solve.sh")); write(os.path.join(b, "solutions", "two", "solve.sh"))
        self.base = {"himalaya_camp": "1", "kind": "base", "seed": {"id": "s"}, "task": "task",
                     "solutions": [{"name": "one", "path": "solutions/one"}, {"name": "two", "path": "solutions/two"}]}
        self.put("base-camp", self.base)

    def tearDown(self):
        shutil.rmtree(self.d)

    def put(self, name, doc):
        write(os.path.join(self.a, name, "camp.json"), json.dumps(doc))

    def climb(self, k, **kw):
        doc = {"himalaya_camp": "1", "kind": "climb", "from": "base-camp", "supplies": "none", "submission": "submission"}
        doc.update(kw)
        write(os.path.join(self.a, f"camp-{k}", "submission", "solve.sh"))
        self.put(f"camp-{k}", doc)

    def errs(self):
        return K.problems(self.a)[0]

    def test_valid_base_camp_only_warns(self):
        e, w = K.problems(self.a)
        self.assertEqual(e, [])
        self.assertTrue(any("no camp yet" in x for x in w))

    def test_valid_ascent_with_two_camps(self):
        self.climb(1, supplies=["the two solutions", "their rewards"], reward=0.5)
        self.climb(2, **{"from": "camp-1"})
        self.assertEqual(K.problems(self.a), ([], []))

    def test_each_required_key(self):
        for key in ("himalaya_camp", "kind", "seed", "task", "solutions"):
            doc = {k: v for k, v in self.base.items() if k != key}
            self.put("base-camp", doc)
            self.assertTrue(self.errs(), key)
        self.put("base-camp", self.base)
        for key in ("from", "supplies", "submission"):
            self.climb(1)
            doc = json.load(open(os.path.join(self.a, "camp-1", "camp.json")))
            doc.pop(key)
            self.put("camp-1", doc)
            self.assertTrue(self.errs(), key)

    def test_task_needs_toml_and_instruction(self):
        os.remove(os.path.join(self.a, "base-camp", "task", "instruction.md"))
        self.assertTrue(any("instruction.md" in x for x in self.errs()))

    def test_missing_or_empty_solution(self):
        shutil.rmtree(os.path.join(self.a, "base-camp", "solutions", "two"))
        os.makedirs(os.path.join(self.a, "base-camp", "solutions", "two"))
        self.assertTrue(any("'two'" in x for x in self.errs()))

    def test_paths_stay_inside_the_camp(self):
        self.put("base-camp", dict(self.base, task="../elsewhere"))
        self.assertTrue(any("inside the camp" in x for x in self.errs()))

    def test_gap_in_camp_numbers(self):
        self.climb(1); self.climb(3)
        self.assertTrue(any("without gaps" in x for x in self.errs()))

    def test_from_must_be_earlier(self):
        self.climb(1, **{"from": "camp-2"}); self.climb(2)
        self.assertTrue(any("earlier camp" in x for x in self.errs()))

    def test_alpine_climb_and_stray_supplies(self):
        self.climb(1, supplies="none")
        self.assertEqual(K.problems(self.a), ([], []))
        write(os.path.join(self.a, "camp-1", "supplies", "note.txt"))
        self.assertTrue(any("supplies/ folder" in x for x in K.problems(self.a)[1]))

    def test_reward_must_be_a_number(self):
        self.climb(1, reward="high")
        self.assertTrue(any("reward" in x for x in self.errs()))

    def test_private_patterns(self):
        write(os.path.join(self.d, ".himalaya-inside"), "acme data co\n")
        self.put("base-camp", dict(self.base, notes="data from Acme Data Co"))
        self.assertTrue(any("must stay inside" in x for x in self.errs()))
        self.put("base-camp", dict(self.base, private={"source": "Acme Data Co", "path": "/Users/someone/x"}))
        self.assertEqual(self.errs(), [])
        self.put("base-camp", dict(self.base, seed={"id": "s", "path": "/Users/someone/seeds/s"}))
        self.assertTrue(any("must stay inside" in x for x in self.errs()))

    def test_new_climb_numbers_and_starts_from_the_top(self):
        d1 = K.new_climb(self.a)
        self.assertTrue(d1.endswith("camp-1"))
        self.assertEqual(json.load(open(os.path.join(d1, "camp.json")))["from"], "base-camp")
        write(os.path.join(d1, "submission", "solve.sh"))
        d2 = K.new_climb(self.a, supplies="everything below")
        doc = json.load(open(os.path.join(d2, "camp.json")))
        self.assertEqual((os.path.basename(d2), doc["from"], doc["supplies"]), ("camp-2", "camp-1", "everything below"))

    def test_cli_check_and_example(self):
        r = subprocess.run([sys.executable, os.path.join(HERE, "camps.py"), "check", os.path.join(HERE, "examples")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
