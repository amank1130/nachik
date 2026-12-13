# Nachik research and implementation plan

Version 0.1, December 13, 2026. Independent research; Self-Teacher requirements unverified.

## Research question

Does generating new practice near independently verified mistakes improve a learner more than random practice when label and update budgets are matched?

The proposed method is **verified failure-guided practice**: generate a challenge, attempt it, verify the answer outside the solver, classify the failure, generate related new challenges, update the learner, then evaluate transfer to unseen tasks. This is a hypothesis, not a novelty or performance claim.

## Phase 0 — verification and experiment contract

Deliverable: [contest verification](contest-verification.md), explicit unknowns, fixed prototype settings, and independent project boundaries. Do not block general experimental work on an unavailable rules page; do not claim eligibility.

## Phase 1 — minimal reproducible learning experiment (current prototype)

**Domain:** binary arithmetic questions: is `a + b >= threshold`, with integer operands 0–99 and thresholds 0–198?

**Learner:** logistic regression with three input weights and a bias, trained by SGD. Features are only separately normalized operands and threshold. The sum, difference, solution, checker trace, and arithmetic rule are not student features. There are no pretrained weights, retrieval notes, LLM calls, or external API costs. This is a small parametric learner, not a language model.

**Generator and checker:** random task generation; generator answer by ordinary integer arithmetic; verifier answer by a separate decimal-column addition implementation. A disagreement aborts the experiment. The agreement audit is not a proof of correctness; boundary and random tests add coverage.

**Arms:**

1. Frozen warm-start learner: establishes performance after the shared initial practice; no subsequent training.
2. Uniform practice: same learner, fresh random tasks each round.
3. Failure-guided practice: same learner, half of proposed tasks drawn near retained verified mistakes, half random. Mutations are local bounded perturbations of operands and threshold, not learned task generation.

The two learning arms start from identical weights within each seed and receive equal unique-label counts and SGD updates. The frozen arm is a reference, not an equal-training-budget control.

**Settings fixed before the first full run:**

| Setting | Value |
|---|---:|
| Seeds | 17, 29, 43, 71, 101 |
| Shared initial examples per seed | 128 |
| Practice rounds | 8 |
| Fresh examples per round per trained arm | 64 |
| Total labels per trained arm | 640 |
| Epochs per labeled batch | 12 |
| SGD updates per trained arm | 7,680 |
| Learning rate | 0.15 |
| Failure-guided proposal fraction | 0.5 |
| Retained failure bank | 256 |
| Operand / threshold mutation radii | 8 / 12 |
| Reserved test examples per seed | 1,024 |

Machine-readable configuration: `configs/prototype-v01.json`.

**Data integrity:** a SHA-256 routing rule assigns canonical task keys to train/test partitions. Keys sort the operands to keep swapped duplicates together. Each arm rejects repeated training keys. Test fingerprints are computed before training; test questions and labels are not given to the curriculum or training routine. All learning completes before final evaluation. Runtime checks reject overlap, verifier disagreement, unequal budgets, and frozen-state mutation.

**Measures:** test accuracy, log loss, Brier score, paired per-seed accuracy difference against uniform, mean and seed spread. Also record training mistakes, label counts, updates, model states, source/config hashes, full practice traces, and elapsed runtime. No formal significance claim from five seeds. Exact reproducibility means numerical results and traces on the same runtime; elapsed time is not deterministic.

**Success for phase 1:** an auditable, reproducible run with actual weight changes, independently checked feedback, equal learning budgets, and zero train/test overlap. Performance superiority is not required to establish that the pipeline works. Negative curriculum results remain in the report.

**Scientific limit:** this is a deliberately easy, linearly separable synthetic problem. The designer supplies the representation, task family, checker, and mutation strategy. It cannot demonstrate autonomous research, general self-teaching, open-ended task generation, or gains in an LLM. A strong result is a systems check, not the final research contribution.

## Phase 2 — generalization and ablations

The bounded milestone in the [v0.2 experiment contract](milestone2-protocol.md) is complete: arithmetic plus Boolean programs, six curriculum controls, separate development/final stages, and an out-of-grammar function stress test. [Results](milestone2-results.md) do not establish a general advantage for failure guidance; the broader generalization gate below remains unmet.

- Add structurally different checkable domains: finite-state transitions, small Boolean programs, and arithmetic procedures. Separate exact-instance holdouts from held-out rules or program compositions.
- Compare failure-guided mutation with uncertainty sampling, repeated failure replay, and fixed curricula, matched on label calls, attempts, update count, and compute where practical.
- Separate the effect of better task selection from simply seeing more difficult examples. Add a shuffled or irrelevant failure-bank control.
- Keep a development split for iteration and introduce a separately versioned final test generator. Do not tune against phase-1 test results while calling them untouched evaluation.
- Measure checker corruption sensitivity and held-out-domain regressions. Record every run and failed configuration.

Gate: reproducible improvements on multiple domains and independent seeds with no material regression; uncertainty estimates and claim scope appropriate to the sample. If no advantage appears, revise or reject the curriculum hypothesis rather than tuning a favorable story.

## Phase 3 — language-model experiment

- Choose a small open model and inspect its license, weight size, tokenizer, and CPU/GPU feasibility. Avoid assuming GPU training is available.
- Use development-only executable tasks. Separate problem proposals from authoritative solutions and reject malformed or unverifiable tasks.
- Implement an adapter for the generator, solver, verifier, and updater. Freeze an equal-budget ordinary-practice baseline.
- Choose and state the learning mechanism: parameter update, context learning, or memory. Do not call added notes a weight-learning result. Prefer a small adapter fine-tune if feasible and rule-compatible.
- Log model/version, token and money budgets, tool calls, label audit cost, training settings, evaluation prompts, regression scores, and checkpoint hashes.
- Run a single bounded local-model smoke test before any larger compute job. No paid API usage, model downloads, or cloud jobs are part of phase 1.

Gate: hardware feasibility, validated task/checker quality, and a new fixed experiment contract. Any contest restrictions obtained meanwhile override assumptions for a contest adapter, not the scientific record of independent runs.

## Phase 4 — release and contest adapter

Publish a clear method, limitations, reproducibility instructions, actual results, and ablations. Prototype 0.1 is released under the MIT License in a dedicated repository. Use a privacy-preserving commit email for public commits.

Map verified official rules to tested interfaces and packaging. Reproduce from a clean environment, confirm no evaluation leakage and no secrets in files or metadata, and prepare a reviewable entry. Submission and contacting organizers are separate from the source release.

## Implementation map

| File | Responsibility |
|---|---|
| `nachik/domain.py` | Typed task domain, split keys, independent checker, task fingerprints |
| `nachik/learner.py` | Trainable student and evaluation measures |
| `nachik/experiment.py` | Curriculum, controls, budget checks, seeds, result reporting |
| `nachik/__main__.py` | CLI, artifact writing, source and artifact hashes |
| `tests/test_research_integrity.py` | Checker boundaries, contamination protections, learning and reproducibility |
| `configs/prototype-v01.json` | Fixed first-run settings |
| `runs/` | Versioned results, model states, traces, and manifests |

## Isolation

Nachik has a dedicated source tree and imports no private code, datasets, or configuration from unrelated projects. The source release is independent of any contest entry. A preliminary entry was emailed as Nachik - amank1130 on December 13, 2026; acceptance and official scoring remain unconfirmed. The checker-only v03 milestone adds feedback-only learning and coin-flip controls; see checker-v03-results.md for results and remaining contest blockers.
