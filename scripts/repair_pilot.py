"""Run only the reviewed, pinned upstream excerpts bundled with this study."""
from collections import defaultdict, deque
from itertools import count
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from nachik.repair import learn, suggest, diff

FIX = ROOT / "tests/fixtures/more_itertools"


def read(name, kind):
    return (FIX / f"{name}.{kind}.txt").read_text(encoding="utf8")


def score(name, source):
    ns = dict(defaultdict=defaultdict, deque=deque)
    exec(compile(source, name, "exec"), ns)
    fn = ns[name]
    case = unittest.TestCase()
    scope = dict(mi=SimpleNamespace(**{name: fn}), count=count)
    exec(read(name, "tests"), scope)
    regression = next(v for k, v in scope.items() if k.startswith("test_"))
    checks = {
        "one": [lambda: case.assertRaises(ValueError, fn, []),
                lambda: case.assertRaises(ValueError, fn, [1, 2]),
                lambda: case.assertEqual(fn([7]), 7)],
        "bucket": [lambda: case.assertEqual(list(fn([1, 2], abs)[1]), [1]),
                   lambda: case.assertEqual(list(fn([1], abs, lambda _: False)[1]), [])],
        "all_unique": [lambda: case.assertTrue(fn([1, 2])),
                       lambda: case.assertFalse(fn([1, 1])),
                       lambda: case.assertFalse(fn(["A", "a"], str.lower))]}
    result = {}
    for i, check in enumerate([lambda: regression(case), *checks[name]]):
        try:
            check()
            result[str(i)] = "pass"
        except (AssertionError, ValueError, TypeError) as error:
            result[str(i)] = type(error).__name__
    return result


def run():
    policy = learn(read("one", "before"), lambda src: set(score("one", src).values()) == {"pass"})
    rows = {}
    for name in ("one", "bucket", "all_unique"):
        source = read(name, "before")
        rows[name] = {p: score(name, suggest(source, p)) for p in ("unchanged", "always", policy)}
        rows[name]["patch"] = diff(name, source, policy)
    return {"learned": policy, "training": "one", "held_out": ["bucket", "all_unique"], "cases": rows}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
