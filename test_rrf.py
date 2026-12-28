import json
from pathlib import Path
import unittest

from rrf import explain


def channel(name, rank=1, revision=1, weight=1):
    return dict(name=name, weight=weight, hits=[dict(id="x", revision=revision, rank=rank)])


class Tests(unittest.TestCase):
    def test_empty_and_zero(self):
        a = channel("a")
        b = dict(channel("b"), hits=[])
        self.assertEqual(explain([a, b])["hits"][0]["score"], 0.5)
        b["weight"] = 0
        self.assertEqual(explain([a, b])["hits"][0]["score"], 1.0)

    def test_tie_and_identity(self):
        result = explain([channel("a"), channel("b", revision=2)])
        self.assertEqual([h["revision"] for h in result["hits"]], [2, 1])

    def test_rank_gaps(self):
        data = json.loads(Path(__file__).with_name("sample.json").read_text())
        top = explain(**data)["hits"][0]
        self.assertEqual(top["id"], "b")
        self.assertAlmostEqual(top["score"], (1/63 + 1/61) / (3/61))
        self.assertAlmostEqual(sum(top["contributions"].values()), top["score"])

    def test_invalid(self):
        for case in ([channel("a", weight=0)], [channel("a"), channel("a")],
                     [channel("x", rank=0)], [channel("b", weight=-1)]):
            with self.assertRaises(ValueError):
                explain(case)
        bad = channel("x")
        bad["hits"].append(dict(id="x", revision=1, rank=2))
        with self.assertRaises(ValueError):
            explain([bad])
