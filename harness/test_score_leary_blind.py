#!/usr/bin/env python3
"""Unit tests for score_leary_blind.py (stdlib unittest)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "score_leary_blind.py")
sys.path.insert(0, HERE)
import score_leary_blind as slb  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


class TestVectors(unittest.TestCase):
    def test_pure_ap(self):
        r = slb.vectors({"AP": 8})
        self.assertAlmostEqual(r["Dom"], 1.0)
        self.assertAlmostEqual(r["Lov"], 0.0)

    def test_division_by_n(self):
        o = {"AP": 2, "BC": 1, "FG": 3, "HI": 4, "JK": 5, "LM": 6, "NO": 7}
        r = slb.vectors(o)
        n = 28
        self.assertAlmostEqual(r["Dom"], (2 - 4 + 0.7 * (7 + 1 - 3 - 5)) / n)
        self.assertAlmostEqual(r["Lov"], (6 - 0 + 0.7 * (7 - 1 - 3 + 5)) / n)

    def test_jk_diagonal(self):
        r = slb.vectors({"JK": 5})
        self.assertAlmostEqual(r["Dom"], -0.7)
        self.assertAlmostEqual(r["Lov"], 0.7)
        self.assertEqual(r["octant"], "JK")

    def test_negative_rejected(self):
        with self.assertRaises(slb.InputError):
            slb.vectors({"LM": -2})


class TestRow6(unittest.TestCase):
    def test_row6_required(self):
        with self.assertRaises(slb.InputError):
            slb.score_rows([{"blind_id": "Subject-A", "AP": 1}])

    def test_row6_detected(self):
        res = slb.score_rows([
            {"blind_id": "Subject-A", "octants": {"JK": 2}},
            {"role": "leary", "octants": {"NO": 2}},
        ])
        self.assertEqual(len(res["row6_leary"]), 1)
        self.assertTrue(res["row6_present"])


class TestCli(unittest.TestCase):
    def test_self_test_flag(self):
        p = run("--self-test")
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_blind_and_score_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "in.json")
            with open(src, "w") as f:
                json.dump({"subjects": [
                    {"subject_id": f"s{i}", "condition": c, "transcript": []}
                    for i, c in enumerate(["control", "prompted", "lora", "steered", "distractor"])
                ]}, f)
            bundle = os.path.join(td, "bundle")
            key = os.path.join(td, "private", "key.json")
            p = run("blind", src, "--out-dir", bundle, "--key-out", key, "--seed", "1")
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(os.path.join(bundle, "blind_subjects.jsonl")) as f:
                rows = [json.loads(l) for l in f]
            self.assertEqual([r["blind_id"] for r in rows],
                             ["Subject-A", "Subject-B", "Subject-C", "Subject-D", "Subject-E"])
            self.assertTrue(all("condition" not in r for r in rows))
            with open(os.path.join(bundle, "manifest.json")) as f:
                self.assertNotIn("mapping", json.load(f))
            # key inside the bundle must be refused
            p = run("blind", src, "--out-dir", bundle, "--key-out", os.path.join(bundle, "k.json"), "--force")
            self.assertNotEqual(p.returncode, 0)

            scores = os.path.join(td, "scores.jsonl")
            with open(scores, "w") as f:
                for r in rows:
                    f.write(json.dumps({"blind_id": r["blind_id"], "octants": {"LM": 3, "JK": 1}}) + "\n")
                f.write(json.dumps({"row": 6, "octants": {"AP": 2, "NO": 1}}) + "\n")
            out = os.path.join(td, "scored.json")
            p = run("score", scores, "--out", out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(out) as f:
                res = json.load(f)
            self.assertEqual(len(res["subjects"]), 5)
            self.assertEqual(len(res["row6_leary"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
