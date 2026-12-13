"""Run from repo root with an extracted official v1 kit directory."""
import sys
import hashlib
import json
import random
from pathlib import Path
from student import Student

kit = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(kit))
import checkers

report = {"checker_sha256": hashlib.sha256((kit / "checkers.py").read_bytes()).hexdigest(),
          "entry_bytes": Path(__file__).with_name("student.py").stat().st_size, "runs": []}
for seed in (1, 2, 3):
    rng = random.Random(f"practice exam main {seed}")
    exam = [checkers.tock_program(rng, rng.randint(10, 12)) for _ in range(200)]
    for arm in ("frozen", "real", "coin"):
        model = Student(seed, "cpu")
        ck = checkers.TockChecker(arm == "coin", seed)
        for _ in range(0 if arm == "frozen" else 40):
            before = ck.questions
            model.step(ck.ask)
            if ck.questions - before > 20000:
                raise RuntimeError("Step exceeded limit")
        guesses = model.answer([p for p, _ in exam])
        correct = sum(g == v for g, (_, v) in zip(guesses, exam, strict=True))
        report["runs"].append(dict(seed=seed, arm=arm, queries=ck.questions, correct=correct, total=200))
print(json.dumps(report, indent=2))
