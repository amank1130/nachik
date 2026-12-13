# Nachik

**By Terminus Technologies**

<p><img src="assets/nachik-mascot.png" width="320" alt="Nachik abstract learning-core mascot and logo" /></p>

**Ask. Test. Learn.**

Python 3.11+ · Standard library only · [MIT License](LICENSE)

Independent open-source AI research into self-generated practice, independent verification, and learning from mistakes. Nachik is named after Nachiketa, the persistent seeker of knowledge in the Katha Upanishad.

The abstract learning-core mascot is Nachik's only logo. See the [brand foundation](docs/brand-foundation.md), [visual identity assets](assets/README.md), and [original mascot concept sheet](assets/abstract-mascot-concept-04.png).

## Coding agent pilot and From Zero update

[Results and reproduction](docs/agent-pilot.md) cover two held-out more-itertools regressions repaired by a rule selected on one example. The new Benny Labs practice kit is available. Our first Tock student passed the size check but underperformed the frozen baseline. This supersedes earlier availability notes below.

## [Try the local Python review beta](beta/README.md)

Run `python beta/server.py` and open http://127.0.0.1:8765 to review one function. The public beta uses the published repair rule. Future core research and contest development continue privately.

## Current status

Prototype 0.1 established an offline, trainable arithmetic-classification experiment. Milestone 2 adds nonlinear Boolean programs, semantic duplicate protection, six curriculum controls, separate development/final evaluation, and a held-out composition stress test. These are small synthetic learners, not an LLM, an autonomous research system, or a verified contest entry.

The [official Self-Teacher page has now been verified](docs/contest-verification.md): entries are open, but Nachik is not yet contest compliant. A preliminary entry email was sent on December 13, 2026; organizer acceptance and official scoring remain unconfirmed. The practice kit is available. Official scoring remains pending. [Research and implementation plan](docs/research-plan.md).

## Checker-only learning: v03

The new learner receives only boolean checker feedback and learns from its own accepted proposals. It is tested against matched-query coin-flip and frozen controls on four-answer synthetic tasks, with no warm-start labels or pretrained weights.

Across ten seeds, held-out accuracy is **44.90% real checker**, **26.69% coin flip**, and **25.52% frozen**. Per-seed adjusted gain is **+15.45 pp** (95% paired-seed bootstrap CI +12.21 to +18.14). Composition transfer is uncertain: +2.08 pp, CI -0.94 to +5.17. These are local synthetic results, not official contest scores.

**35 tests pass.** An independent rerun reproduced training and evaluation artifacts byte for byte. [Protocol](docs/checker-v03-protocol.md) · [Findings and compliance gaps](docs/checker-v03-results.md) · [Run report](runs/checker-v03-evaluation/report.md) · [Reproduction audit](runs/checker-v03-verification.json).

```sh
python -m nachik.checker_experiment train --out runs/local-checker-training
python -m nachik.checker_experiment evaluate --run runs/local-checker-training --out runs/local-checker-evaluation
```

See the newer From Zero pilot above for practice integration and size checks. The current repository is a research release, not a certified contest payload.

## Milestone 2: cross-domain controls

The [registered protocol](docs/milestone2-protocol.md) and [configuration](configs/milestone2-v02.json) specify the experiment before final evaluation. Policies: uniform, failure-guided, uncertainty sampling, historical-error replay, ordinary-history-guided mutation, and a fixed curriculum, plus a frozen reference. Label calls, updates, and candidate-attempt budgets match across trained policies; replay has fewer unique tasks and is reported accordingly.

The Boolean task uses a small neural network instead of the arithmetic linear classifier. Truth-equivalent Boolean expressions share split keys, and the composition test excludes all truth functions seen under the training grammars.

Run each stage into a fresh directory:

```sh
python -m unittest discover -s tests -v
python -m nachik.milestone2 develop --out runs/local-m2-development
python -m nachik.milestone2 train --out runs/local-m2-training
python -m nachik.milestone2 evaluate --run runs/local-m2-training --out runs/local-m2-evaluation
```

The training command saves model states, practice/candidate traces, cost ledgers, and fingerprints without reporting final accuracy. The separate evaluator rejects changed source/config/artifact commitments, unmatched budgets, or contaminated evaluation keys. Once final scores are read, do not tune on that evaluation and call it untouched.

[Full milestone-2 findings and limitations](docs/milestone2-results.md) · [All policies and seeds](runs/milestone2-v02-final-evaluation/report.md) · [Development report](runs/milestone2-v02-development/evaluation/report.md).

| Final evaluation, 10 seeds | Uniform | Failure-guided | Paired gain |
|---|---:|---:|---:|
| Arithmetic | 96.07% | 89.04% | -7.03 pp |
| Boolean programs | 64.14% | 65.72% | +1.59 pp |
| Boolean composition stress test | 61.11% | 61.67% | +0.56 pp |

**No general advantage is established.** Arithmetic regressed; the paired-seed bootstrap intervals for the Boolean and composition gains include zero. Final settings were not changed after observing outcomes. All 22 tests pass, and a fresh-process rerun reproduced the deterministic training and final-evaluation artifacts exactly. The broader phase-2 generalization gate remains unmet.

## First recorded result

| Approach | Mean reserved-test accuracy, 5 seeds |
|---|---:|
| Frozen after initial practice | 96.48% |
| Uniform additional practice | 97.58% |
| Failure-guided additional practice | 98.71% |

Failure guidance gained 1.13 percentage points on average over uniform practice, with positive gains in 4 of 5 seeds. Both learning arms used 640 labels and 7,680 SGD updates per seed. This is a narrow synthetic-domain observation, not evidence of general AI improvement or contest performance.

[Full report](runs/prototype-v01/report.md), [results and learned states](runs/prototype-v01/results.json), and [completion record](docs/prototype-status.md). All 7 original integrity tests passed. A separate rerun reproduced the results, practice traces, and report byte for byte. These historical artifacts retain their original source hashes; use the corresponding original commit to reproduce those hashes exactly.

## Run locally

Python 3.11 or newer. Standard library only; no installation, API keys, model download, or network access needed.

From this directory:

```powershell
python -m unittest discover -s tests -v
python -m nachik --config configs/prototype-v01.json --out runs/local-01
```

If Windows' `python` command points to an unavailable Store alias, use the full path to a working interpreter. The optional PowerShell helper can use a local uv interpreter, an explicit `-PythonPath`, or Python on PATH:

```powershell
.\run-local.ps1 -Mode test
.\run-local.ps1 -Mode experiment
```

The CLI refuses an existing output directory. To reproduce without replacing the recorded first run:

```powershell
python -m nachik --config configs/prototype-v01.json --out runs/local-reproduction-01
```

Outputs: `report.md`, `results.json` (including learned states), `practice.jsonl`, and `manifest.json`. The manifest records source-independent artifact hashes and runtime; `results.json` records source/config hashes. Full results are meaningful even if failure-guided practice loses.

## How it works

1. Generate bounded arithmetic questions.
2. Let a learned classifier attempt them.
3. Check answers with a separate decimal-column arithmetic implementation; audit against the generator's arithmetic.
4. Keep verified mistakes and create nearby new questions, mixed with uniform questions.
5. Update three numerical weights and a bias by SGD.
6. After training, evaluate on a reserved partition with no exact or swapped-operand duplicates in training.

All questions are variants of `a + b >= threshold`. The learner sees normalized `a`, `b`, and `threshold`, not their sum or answer. The designer provides the task family and feedback algorithm. This narrow, easy baseline validates research infrastructure; it does not establish broad self-learning or a novel algorithm.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) for experimental standards and development instructions. Code, documentation, and included assets are distributed under the [MIT License](LICENSE). Review the licenses of any models, data, or dependencies added in future work.

Nachik is an independent project. A preliminary Self-Teacher entry email was sent on December 13, 2026 as Nachik - amank1130, disclosing the current limitations and requesting official checker access. This does not establish acceptance or an official score. The current prototype uses original code and the Python standard library. Its mascot concept was generated with an image-generation tool; see the provenance in the brand foundation.
