# Milestone 2: implementation and results

December 13, 2026. The bounded cross-domain milestone is complete. The broader phase-2 generalization gate is **not passed** by these results.

The implementation, registered protocol, fixed configuration, tests, and development artifacts were published in [commit c5f6e8a](https://github.com/amank1130/nachik/commit/c5f6e8a80163b3b8647f81f432d64e43a4b2dbbb) before final training and evaluation. No policy, seed, learning rate, budget, or architecture was changed after final evaluation.

## Main finding

The experiment does not establish a general advantage for failure-guided practice.

| Evaluation | Uniform practice | Failure-guided practice | Paired gain | Seed bootstrap 95% interval |
|---|---:|---:|---:|---:|
| Arithmetic final | 96.07% | 89.04% | -7.03 pp | [-11.13, -3.16] pp |
| Boolean final | 64.14% | 65.72% | +1.59 pp | [-1.59, +5.17] pp |
| Boolean composition stress test | 61.11% | 61.67% | +0.56 pp | [-1.63, +2.92] pp |

There are ten registered training seeds. Failure guidance beat uniform on zero arithmetic seeds and five Boolean-final seeds. The Boolean and composition intervals include zero. These intervals describe training-seed variation conditional on small public synthetic task pools, not transfer to independent domains or real applications.

Failure guidance also gave worse mean log loss and Brier score than uniform on all three evaluations, despite its small Boolean accuracy gains. On Boolean final it scored 0.14 percentage points below the frozen warm-start learner; on composition it improved 5.42 points over frozen. The composition condition shifts both syntax and function family, so it does not isolate syntax as the cause.

Ordinary-history-guided mutation slightly exceeded failure guidance on composition (62.71% versus 61.67%). These exploratory controls do not demonstrate that verified-error targeting is uniquely responsible for the observed transfer. Replay-only practice performed poorly and used far fewer distinct questions; it should not be treated as a strong new-data baseline.

## What changed

- Added independently checked Boolean-program tasks and an actual nonlinear, trainable tanh network.
- Canonicalized Boolean tasks by full truth function plus assignment, so equivalent expressions cannot leak across splits.
- Added uniform, failure-guided, uncertainty, replay, ordinary-history-guided, and fixed-curriculum policies, with a frozen reference.
- Matched feedback-query, SGD-update, and candidate-attempt budgets. Recorded unique labels, repeated questions, proposal rejection, errors, and timings separately.
- Split development, final training, and final evaluation into separate CLI stages. The evaluator checks commitments, budgets, and contamination and never calls training.
- Added complete practice/candidate traces, model checkpoints, evaluation fingerprints, source/config/artifact hashes, and a fresh-process reproduction.

Each trained arm used 128 allocated feedback queries, 1,536 SGD updates, and 192 post-warm-start candidate attempts. Five policies used 128 distinct labeled questions; replay averaged 36.8 on arithmetic and 36.4 on Boolean programs. Initial checks and warm training are shared across policies. Complete compute is not equal: proposal counts and elapsed time vary, and dataset canonicalization is not included in the label budget.

## Difference from prototype 0.1

This is a new experiment, not a direct numerical rerun of the first study. It uses a lower label budget (128 rather than 640), candidate-pool selection, ten different final seeds, and new partitioning. The original recorded positive result is preserved. It was narrow evidence and did not predict robust improvements under the new conditions.

## Tests and reproducibility

The suite now has 22 tests. It includes exhaustive agreement across all 1,296 raw Boolean programs/assignments, hand-calculated truth fixtures, semantic partition disjointness, a finite-difference gradient check, an XOR-learning sanity check, corrupted-checker rejection, no-final-task feedback, matched real checker calls, budget-drift rejection, serialization, hash tampering, and an evaluator test that forbids both learner training methods.

A separate fresh-process run reproduced `training.json`, `practice.jsonl`, `candidates.jsonl`, final `results.json`, and `report.md` byte for byte on the same Python runtime and platform. Timings are deliberately excluded. Git attributes preserve recorded bytes; exact floating-point reproduction across different operating systems or math libraries is not guaranteed.

A clean export of the preregistered public source also passed all 22 tests and reproduced final evaluation exactly. The [post-experiment audit](../runs/milestone2-v02-verification.json) independently rechecked 11,520 selected-practice labels and 640 shared initial labels, 480 candidate-decision records, all 120 trained-policy ledgers, and the five reproduced artifact hashes. These post-experiment checks are outside the training-feedback budget.

To repeat the artifact audit after reproducing the registered runs:

```sh
python scripts/audit_milestone2.py --out runs/local-m2-audit.json
```

## Artifacts

- [Registered protocol](milestone2-protocol.md) and [configuration](../configs/milestone2-v02.json).
- [Development notes](milestone2-development-notes.md) and [development report](../runs/milestone2-v02-development/evaluation/report.md).
- [Final training and checkpoints](../runs/milestone2-v02-final-training/training.json), [selected practice](../runs/milestone2-v02-final-training/practice.jsonl), and [candidate decisions](../runs/milestone2-v02-final-training/candidates.jsonl).
- [Full final report, including every policy and seed](../runs/milestone2-v02-final-evaluation/report.md) and [machine-readable scores](../runs/milestone2-v02-final-evaluation/results.json).
- [Reproduction training](../runs/milestone2-v02-reproduction-training/manifest.json) and [reproduction evaluation](../runs/milestone2-v02-reproduction-evaluation/manifest.json).

## Next research decision

Do not scale or promote the current failure-targeting heuristic as generally superior. The next hypothesis should investigate retaining representative coverage while targeting errors, and whether a more structural learner transfers better than positional-token MLP features. Use development-only feedback to design that experiment and register a new final protocol before evaluating it. Larger domains and an LLM adapter remain future work. No contest-compliance claim follows from this study.
