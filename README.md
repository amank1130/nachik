# Nachik

![Nachik logo](assets/nachik-logo.svg)

**Ask. Test. Learn.**

Python 3.11+ · Standard library only · [MIT License](LICENSE)

Independent open-source AI research into self-generated practice, independent verification, and learning from mistakes. Nachik is named after Nachiketa, the persistent seeker of knowledge in the Katha Upanishad.

The abstract mascot is an expressive geometric learning core. The separate SVG logo simplifies its geometry into a fixed identity. See the [brand foundation](docs/brand-foundation.md) and [visual identity assets](assets/README.md).

<p><img src="assets/abstract-mascot-concept-04.png" width="640" alt="Nachik abstract mascot: exploring, checking, and learning" /></p>

## Current status

Prototype 0.1 is an offline, trainable arithmetic-classification experiment. It compares failure-guided new practice with random practice at equal label and update budgets. It is not an LLM, an autonomous research system, or a verified contest entry.

The [Self-Teacher requirements could not be verified](docs/contest-verification.md). No deadline, eligibility, prize, scoring rule, or compliance claim is assumed. [Research and implementation plan](docs/research-plan.md).

## First recorded result

| Approach | Mean reserved-test accuracy, 5 seeds |
|---|---:|
| Frozen after initial practice | 96.48% |
| Uniform additional practice | 97.58% |
| Failure-guided additional practice | 98.71% |

Failure guidance gained 1.13 percentage points on average over uniform practice, with positive gains in 4 of 5 seeds. Both learning arms used 640 labels and 7,680 SGD updates per seed. This is a narrow synthetic-domain observation, not evidence of general AI improvement or contest performance.

[Full report](runs/prototype-v01/report.md), [results and learned states](runs/prototype-v01/results.json), and [completion record](docs/prototype-status.md). All 7 integrity tests passed. A separate rerun reproduced the results, practice traces, and report byte for byte.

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

Nachik is an independent project. No contest entry has been submitted or organizer contacted. The current prototype uses original code and the Python standard library. Its mascot concept was generated with an image-generation tool; see the provenance in the brand foundation.
