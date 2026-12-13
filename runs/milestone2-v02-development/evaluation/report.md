# Nachik milestone 2 — development evaluation

Two synthetic domains; no LLM, autonomous-research, novelty, or contest-performance claim.

## Primary comparison: failure-guided minus uniform

| Domain / split | Mean gain | Paired seed bootstrap 95% interval | Positive seeds |
|---|---:|---:|---:|
| arithmetic/development | +2.99 pp | [-3.12, +10.55] pp | 2/3 |
| boolean_programs/development | -2.78 pp | [-3.12, -2.08] pp | 0/3 |

## arithmetic/development

| Policy | Mean accuracy | Log loss | Brier | Mean unique training labels |
|---|---:|---:|---:|---:|
| frozen | 85.81% | 0.3898 | 0.1168 | 32.0 |
| uniform | 91.02% | 0.2479 | 0.0715 | 128.0 |
| failure_guided | 94.01% | 0.2381 | 0.0644 | 128.0 |
| uncertainty | 91.80% | 0.2511 | 0.0715 | 128.0 |
| replay | 54.69% | 1.4055 | 0.3844 | 32.0 |
| history_guided | 92.58% | 0.2223 | 0.0603 | 128.0 |
| fixed_curriculum | 97.40% | 0.2043 | 0.0512 | 128.0 |

## boolean_programs/development

| Policy | Mean accuracy | Log loss | Brier | Mean unique training labels |
|---|---:|---:|---:|---:|
| frozen | 56.94% | 1.0587 | 0.3206 | 32.0 |
| uniform | 63.89% | 1.0361 | 0.2842 | 128.0 |
| failure_guided | 61.11% | 1.2871 | 0.3163 | 128.0 |
| uncertainty | 56.60% | 1.3381 | 0.3378 | 128.0 |
| replay | 50.35% | 1.8830 | 0.4246 | 32.0 |
| history_guided | 62.85% | 1.2698 | 0.3085 | 128.0 |
| fixed_curriculum | 61.81% | 0.9618 | 0.2897 | 128.0 |

## Per-seed results

| Domain / split | Seed | Policy | Accuracy | Label calls | Updates | Candidate attempts |
|---|---:|---|---:|---:|---:|---:|
| arithmetic/development | 211 | frozen | 89.45% | 32 | 384 | 0 |
| arithmetic/development | 211 | uniform | 91.41% | 128 | 1536 | 192 |
| arithmetic/development | 211 | failure_guided | 88.28% | 128 | 1536 | 192 |
| arithmetic/development | 211 | uncertainty | 94.14% | 128 | 1536 | 192 |
| arithmetic/development | 211 | replay | 43.36% | 128 | 1536 | 192 |
| arithmetic/development | 211 | history_guided | 93.75% | 128 | 1536 | 192 |
| arithmetic/development | 211 | fixed_curriculum | 95.31% | 128 | 1536 | 192 |
| arithmetic/development | 223 | frozen | 88.67% | 32 | 384 | 0 |
| arithmetic/development | 223 | uniform | 85.55% | 128 | 1536 | 192 |
| arithmetic/development | 223 | failure_guided | 96.09% | 128 | 1536 | 192 |
| arithmetic/development | 223 | uncertainty | 96.88% | 128 | 1536 | 192 |
| arithmetic/development | 223 | replay | 68.75% | 128 | 1536 | 192 |
| arithmetic/development | 223 | history_guided | 91.02% | 128 | 1536 | 192 |
| arithmetic/development | 223 | fixed_curriculum | 98.05% | 128 | 1536 | 192 |
| arithmetic/development | 227 | frozen | 79.30% | 32 | 384 | 0 |
| arithmetic/development | 227 | uniform | 96.09% | 128 | 1536 | 192 |
| arithmetic/development | 227 | failure_guided | 97.66% | 128 | 1536 | 192 |
| arithmetic/development | 227 | uncertainty | 84.38% | 128 | 1536 | 192 |
| arithmetic/development | 227 | replay | 51.95% | 128 | 1536 | 192 |
| arithmetic/development | 227 | history_guided | 92.97% | 128 | 1536 | 192 |
| arithmetic/development | 227 | fixed_curriculum | 98.83% | 128 | 1536 | 192 |
| boolean_programs/development | 211 | frozen | 53.12% | 32 | 384 | 0 |
| boolean_programs/development | 211 | uniform | 62.50% | 128 | 1536 | 192 |
| boolean_programs/development | 211 | failure_guided | 59.38% | 128 | 1536 | 192 |
| boolean_programs/development | 211 | uncertainty | 55.21% | 128 | 1536 | 192 |
| boolean_programs/development | 211 | replay | 53.12% | 128 | 1536 | 192 |
| boolean_programs/development | 211 | history_guided | 58.33% | 128 | 1536 | 192 |
| boolean_programs/development | 211 | fixed_curriculum | 60.42% | 128 | 1536 | 192 |
| boolean_programs/development | 223 | frozen | 64.58% | 32 | 384 | 0 |
| boolean_programs/development | 223 | uniform | 64.58% | 128 | 1536 | 192 |
| boolean_programs/development | 223 | failure_guided | 62.50% | 128 | 1536 | 192 |
| boolean_programs/development | 223 | uncertainty | 58.33% | 128 | 1536 | 192 |
| boolean_programs/development | 223 | replay | 52.08% | 128 | 1536 | 192 |
| boolean_programs/development | 223 | history_guided | 61.46% | 128 | 1536 | 192 |
| boolean_programs/development | 223 | fixed_curriculum | 70.83% | 128 | 1536 | 192 |
| boolean_programs/development | 227 | frozen | 53.12% | 32 | 384 | 0 |
| boolean_programs/development | 227 | uniform | 64.58% | 128 | 1536 | 192 |
| boolean_programs/development | 227 | failure_guided | 61.46% | 128 | 1536 | 192 |
| boolean_programs/development | 227 | uncertainty | 56.25% | 128 | 1536 | 192 |
| boolean_programs/development | 227 | replay | 45.83% | 128 | 1536 | 192 |
| boolean_programs/development | 227 | history_guided | 68.75% | 128 | 1536 | 192 |
| boolean_programs/development | 227 | fixed_curriculum | 54.17% | 128 | 1536 | 192 |

## Limits and interpretation

All trained arms match feedback queries, SGD updates, and candidate-attempt counts. Replay uses fewer unique examples; selected repeats are rechecked rather than passed off as new labels. Initial labels and their checks are shared across arms, while ledgers allocate that shared cost to each comparison arm.
Candidate proposal counts and elapsed times vary and are recorded in the training artifacts. Complete compute is not matched. Generator-side Boolean truth-table canonicalization is dataset preparation, not learner feedback; its work is outside the training-label ledger.
Boolean final and composition pools are tiny and shared across seeds. Seed bootstrap intervals are conditional on these public synthetic task families, not independent domains or real-world generalization. Primary comparisons were specified before final evaluation; other controls are exploratory without multiplicity-adjusted significance claims.
The composition stress test shifts both syntax and truth functions. Any drop cannot be causally attributed to syntax alone. A 53-input MLP is a limited baseline; poor transfer can reflect the representation or model as well as the curriculum.
Development and final partitions are namespaced separately from v0.1; their task family was already known. The final evaluator checks hashes, budgets, split commitments, and key overlap, but these are local integrity checks rather than protection from a malicious experimenter.
No superiority is presumed. Negative gains, regressions, all seeds, and all registered policies are included. This bounded milestone does not by itself pass the broader phase-2 generalization gate.
