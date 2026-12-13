# Can one correction prevent a related coding mistake?

We tested a small Python patch selector on historical bugs in more-itertools.
A user can supply an object that evaluates to false while still being a valid
argument. Testing truthiness silently discards it. This matters when, for
example, a caller supplies a validator that rejects every key.

The selector tried leaving the code alone, always using the provided argument,
and checking whether it was supplied using an explicit None comparison.
It selected the first candidate passing one upstream regression method
(two assertions) and three ordinary checks on [one](https://github.com/more-itertools/more-itertools/commit/def2dabea858b6ecb84ee0c52e6e07929f2c409c).
The same choice was then applied without further feedback to
[bucket](https://github.com/more-itertools/more-itertools/commit/67fcf640477c78605580f5ee703a54c73c1e7a8a)
and [all_unique](https://github.com/more-itertools/more-itertools/commit/71e070b35d8c136484e91189719c2a4eccd36fc3).

| Policy on two held-out functions | Regression methods passed | Ordinary checks passed |
|---|---:|---:|
| Unchanged | 0/2 | 5/5 |
| Always use argument | 2/2 | 2/5 |
| Selected None check | 2/2 | 5/5 |

The ordinary checks distinguish two repairs that both appear successful on
the narrow bug tests. See [patches and outcomes](../runs/repair-pilot.json).
Check 0 is the upstream regression. Numbered checks above zero are our controls.

This retrospective demonstration uses hand-picked cases and hand-written
candidate rules informed by the upstream fixes. A fixed None check would
perform equally well here. The learner selects a policy, with no language
model training or evidence yet of fewer mistakes by a live coding agent.
The tests cover selected excerpts only. The one patch does not address
upstream's separate eager repr issue. Suggestions require review because some
APIs intentionally use truthiness. Only run the harness on trusted fixtures.

Run `python scripts/repair_pilot.py` and `python -m unittest discover -s tests -q`.
The [MIT-licensed excerpts](../tests/fixtures/more_itertools/LICENSE) come from
more_itertools/more.py in each parent and tests/test_more.py in each fix,
with revision headers and test indentation adjusted. No upstream changes.
Next compare an agent with and without these suggestions on independently
selected repositories including intentional false-value defaults.

## From Zero practice

Benny Labs released its [v1 practice kit](https://bennylabs.org/downloads/self-teacher-kit.zip).
The [single-file student](../contest/student.py) learns suffix frequencies
from repeated affirmative feedback on generated programs. It uses the starter
vocabulary and guesses digits only. It cannot represent larger answers.
The kit size check passed at 1,598 bytes out of 102,400. A short home-judge
smoke run reached 7.5% after 69,495 questions.

In a separate three-seed [practice comparison](../runs/tock-pilot.json),
real feedback scored 77/600 (12.83%), frozen and coin each 85/600 (14.17%).
Each trained arm generated 40,000 proposals per seed. Repeated checks made
query counts unequal. No evidence of improvement. Defaulting to zero earns
chance credit even without learning. The coin copy scored above zero and
real performance fell well short of 75%. No official score or new submission.

Extract the kit outside the repository. Replace KIT with its directory.

```sh
python KIT/size_check.py from-zero contest/student.py
python KIT/try_from_zero.py contest/student.py --minutes 0.02 --out home.json
python contest/practice.py KIT
```

The timed smoke run varies by machine. The comparison uses fixed seeds and
the official checker with the home judge's practice exam generation method.
The next experiment should test sequence learning beyond suffix counts.
