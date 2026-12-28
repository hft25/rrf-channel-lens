"""Explain normalized reciprocal rank fusion for versioned records."""
import argparse
from fractions import Fraction
import json
from pathlib import Path


def explain(channels, constant=60):
    if type(constant) is not int or constant <= 0:
        raise ValueError("expected positive integer rank constant")
    weights, parts = {}, {}
    upper = Fraction(0)
    for ch in channels:
        name, weight = ch["name"], ch["weight"]
        if not isinstance(name, str) or not name.strip() or name in weights:
            raise ValueError("empty or duplicate channel")
        if type(weight) not in (int, float) or weight < 0:
            raise ValueError("expected nonnegative numeric weight")
        weight = Fraction(str(weight))
        weights[name] = weight
        # 启用但无命中的通道仍提供理论最高分，不能只算命中通道。
        upper += weight / (constant + 1)
        previous, seen = 0, set()
        for hit in ch["hits"]:
            key = (hit["id"], hit["revision"])
            rank = hit["rank"]
            if not isinstance(key[0], str) or not key[0] or type(key[1]) is not int or key[1] < 0:
                raise ValueError("invalid artifact identity")
            if type(rank) is not int or rank <= previous or key in seen:
                raise ValueError("expect increasing ranks and unique versions per channel")
            seen.add(key)
            previous = rank
            if weight:
                parts.setdefault(key, {})[name] = weight / (constant + rank)
    if not upper:
        raise ValueError("enable at least one positive weight")

    # 先以精确分数排序，再转成可展示的小数；同名同分时优先较新版本。
    scores = {key: sum(values.values()) / upper for key, values in parts.items()}
    order = sorted(parts, key=lambda key: (-scores[key], key[0], -key[1]))
    hits = [dict(id=key[0], revision=key[1], score=float(scores[key]),
                 contributions={name: float(value / upper) for name, value in parts[key].items()})
            for key in order]
    return dict(upper=float(upper), hits=hits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        print(json.dumps(explain(data["channels"], data.get("constant", 60)), allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
