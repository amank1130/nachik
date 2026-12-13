# Checker-only learning: v03

December 13, 2026. Protocol/code committed before the run at
`b5405d578d4ae0f444f5dcab49a45725174330c7`. This experiment implements accepted-only
self-training with boolean feedback and a matched coin-flip control. It does
not implement the official Tock environment or establish contest compliance.

## Findings

| Public held-out split | Frozen | Coin-flip feedback | Real feedback | Adjusted gain, paired-seed 95% CI |
|---|---:|---:|---:|---:|
| Final, 145 four-answer tasks | 25.52% | 26.69% | 44.90% | +15.45 pp [12.21, 18.14] |
| Composition, 288 tasks | 26.70% | 23.85% | 30.03% | +2.08 pp [-0.94, 5.17] |

Adjusted gain is calculated within each seed as real minus the better of frozen
and coin-flip accuracy, then averaged. Consequently, it is not the difference
between the displayed aggregate means. All ten final-split seed gains are
positive; six of ten composition gains are positive. Composition transfer is
uncertain. Bootstrap intervals resample seeds, conditional on these fixed pools.

Each trained arm makes 2,048 checker calls per seed. The arms share initial
weights and task schedules; proposed answers can diverge as the weights change.
Accepted-update counts differ. This matches checker budgets, not compute or
gradient updates. The gain supports use of genuine feedback in this setting,
not superiority over every alternative self-teaching algorithm.

## What changed

The learner receives only numeric feature vectors and opaque identifiers. It
samples one of four answers, receives one boolean, and trains on its own answer
only when accepted. It never reads a correct label, converts rejection into an
answer, or imports the task interpreter. The trusted local harness owns task
semantics, partitioning, and final labels. This is API separation inside Python,
not a hostile-code sandbox. The paired task is synthetic, using a previously
studied public family; it is not novel language acquisition from nothing.

Training and final evaluation are separate commands. Training saves source,
protocol/config commitments, every proposal/feedback bit and final weights.
Evaluation verifies those commitments, audits all feedback, checks budgets and
frozen weights, and does not train. Two independently launched runs reproduce
training, manifests, results and reports byte for byte on Python 3.13.14/Windows.
See [audit](../runs/checker-v03-verification.json), [report](../runs/checker-v03-evaluation/report.md)
and [all seed results](../runs/checker-v03-evaluation/results.json).

35 tests pass, including accepted-candidate targets, no updates on rejection,
non-boolean feedback rejection, exhaustive four-answer checker agreement,
coin-stream independence, disjoint semantic splits, deterministic replay,
artifact/source/feedback/budget tampering, and read-only evaluation. Existing
milestone-2 source and artifacts were preserved.

## Reproduce

```sh
python -m unittest discover -s tests -v
python -m nachik.checker_experiment train --out runs/local-checker-training
python -m nachik.checker_experiment evaluate --run runs/local-checker-training --out runs/local-checker-evaluation
python scripts/audit_checker_v03.py --out runs/local-checker-audit.json
```

The audit command checks the two published run directories, not a newly named
local run. Runtime memory/time may vary; exact artifact reproduction was tested
on the recorded Python/platform only.

## Contest readiness

| Requirement | Status |
|---|---|
| Learner uses only checker feedback | Implemented and tested locally |
| Coin-flip and untouched controls | Implemented and tested locally |
| Random initialization, no pretrained weights | Implemented for this local student |
| Official Tock tasks/checker and entry interface | Blocked: no public download on official page at recheck |
| Official GPU/time and checker-query measurement | Not measured in official environment |
| From Zero coin-flip score stays zero on Tock | Not tested; this synthetic coin-flip score is nonzero |
| Entry packaging, dependency closure and size audit | Pending official interface; whole repository is not an entry payload |
| Head Start supplied model and packed-information limit | Not implemented/audited; this study targets a From Zero-style mechanism |
| Acceptance or official score | Unconfirmed; preliminary registration email was sent |

Next: implement an adapter against the organizer's actual interface, retain this
feedback-only boundary, audit an isolated entry package, and run its official
Tock controls. No additional organizer message was sent during this milestone.
