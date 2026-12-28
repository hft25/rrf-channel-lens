"""Optional numerical check against a trusted PowerContext checkout."""
from pathlib import Path
import random
import runpy
import sys

from rrf import explain


def run(source):
    lib = runpy.run_path(str(source / "src/powercontext/artifacts/fusion.py"))
    params = lib["RrfParameters"]()
    rng, worst, count = random.Random(28), 0.0, 0
    for _ in range(100):
        channels, request = [], []
        for name in ("fts", "vector", "title"):
            weight = 1.0 if name == "fts" else rng.choice([0.0, 0.5, 1.0])
            sample = rng.sample(range(15), rng.randint(0, 10))
            ranks = sorted(rng.sample(range(1, 31), len(sample)))
            hits = [dict(id=str(i), revision=1, rank=r) for i, r in zip(sample, ranks)]
            request.append(dict(name=name, weight=weight, hits=hits))
            candidates = tuple(lib["FusionCandidate"](str(i), r) for i, r in zip(sample, ranks))
            channels.append(lib["FusionChannel"](name, weight, candidates))
        expected = lib["fuse_rrf"](channels, params, tie_break=str)
        found = explain(request)["hits"]
        if [h.key for h in expected] != [h["id"] for h in found]:
            raise AssertionError("ranking mismatch")
        for left, right in zip(expected, found):
            count += 1
            worst = max(worst, abs(left.score - right["score"]))
    if worst > 1e-12:
        raise AssertionError(worst)
    print("rankings", 100, "scores", count, "max error", worst)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
