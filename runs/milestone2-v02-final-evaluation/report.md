# Nachik milestone 2 — final evaluation

Two synthetic domains; no LLM, autonomous-research, novelty, or contest-performance claim.

## Primary comparison: failure-guided minus uniform

| Domain / split | Mean gain | Paired seed bootstrap 95% interval | Positive seeds |
|---|---:|---:|---:|
| arithmetic/final | -7.03 pp | [-11.13, -3.16] pp | 0/10 |
| boolean_programs/final | +1.59 pp | [-1.59, +5.17] pp | 5/10 |
| boolean_programs/composition | +0.56 pp | [-1.63, +2.92] pp | 5/10 |

## arithmetic/final

| Policy | Mean accuracy | Log loss | Brier | Mean unique training labels |
|---|---:|---:|---:|---:|
| failure_guided | 89.04% | 0.2674 | 0.0798 | 128.0 |
| fixed_curriculum | 91.50% | 0.2377 | 0.0675 | 128.0 |
| frozen | 87.87% | 0.3809 | 0.1123 | 32.0 |
| history_guided | 93.52% | 0.2259 | 0.0616 | 128.0 |
| replay | 51.97% | 1.5785 | 0.4231 | 36.8 |
| uncertainty | 91.62% | 0.2423 | 0.0687 | 128.0 |
| uniform | 96.07% | 0.2119 | 0.0545 | 128.0 |

## boolean_programs/final

| Policy | Mean accuracy | Log loss | Brier | Mean unique training labels |
|---|---:|---:|---:|---:|
| failure_guided | 65.72% | 1.1799 | 0.2825 | 128.0 |
| fixed_curriculum | 62.41% | 1.0461 | 0.2909 | 128.0 |
| frozen | 65.86% | 0.9646 | 0.2647 | 32.0 |
| history_guided | 65.66% | 0.9423 | 0.2632 | 128.0 |
| replay | 55.24% | 1.9531 | 0.3918 | 36.4 |
| uncertainty | 65.52% | 1.1678 | 0.2810 | 128.0 |
| uniform | 64.14% | 0.9376 | 0.2713 | 128.0 |

## boolean_programs/composition

| Policy | Mean accuracy | Log loss | Brier | Mean unique training labels |
|---|---:|---:|---:|---:|
| failure_guided | 61.67% | 1.2306 | 0.3074 | 128.0 |
| fixed_curriculum | 56.77% | 1.2047 | 0.3318 | 128.0 |
| frozen | 56.25% | 1.2247 | 0.3360 | 32.0 |
| history_guided | 62.71% | 1.0498 | 0.2902 | 128.0 |
| replay | 55.69% | 1.8565 | 0.3855 | 36.4 |
| uncertainty | 59.41% | 1.4499 | 0.3306 | 128.0 |
| uniform | 61.11% | 1.0425 | 0.2936 | 128.0 |

Failure-guided minus frozen on composition: **+5.42 pp**. A negative value is a regression and is retained.

## Per-seed results

| Domain / split | Seed | Policy | Accuracy | Label calls | Updates | Candidate attempts |
|---|---:|---|---:|---:|---:|---:|
| arithmetic/final | 307 | failure_guided | 92.38% | 128 | 1536 | 192 |
| arithmetic/final | 307 | fixed_curriculum | 93.55% | 128 | 1536 | 192 |
| arithmetic/final | 307 | frozen | 87.70% | 32 | 384 | 0 |
| arithmetic/final | 307 | history_guided | 97.66% | 128 | 1536 | 192 |
| arithmetic/final | 307 | replay | 47.27% | 128 | 1536 | 192 |
| arithmetic/final | 307 | uncertainty | 77.93% | 128 | 1536 | 192 |
| arithmetic/final | 307 | uniform | 94.53% | 128 | 1536 | 192 |
| arithmetic/final | 311 | failure_guided | 85.74% | 128 | 1536 | 192 |
| arithmetic/final | 311 | fixed_curriculum | 87.30% | 128 | 1536 | 192 |
| arithmetic/final | 311 | frozen | 88.48% | 32 | 384 | 0 |
| arithmetic/final | 311 | history_guided | 91.99% | 128 | 1536 | 192 |
| arithmetic/final | 311 | replay | 47.27% | 128 | 1536 | 192 |
| arithmetic/final | 311 | uncertainty | 95.31% | 128 | 1536 | 192 |
| arithmetic/final | 311 | uniform | 98.83% | 128 | 1536 | 192 |
| arithmetic/final | 313 | failure_guided | 79.10% | 128 | 1536 | 192 |
| arithmetic/final | 313 | fixed_curriculum | 90.04% | 128 | 1536 | 192 |
| arithmetic/final | 313 | frozen | 73.05% | 32 | 384 | 0 |
| arithmetic/final | 313 | history_guided | 96.09% | 128 | 1536 | 192 |
| arithmetic/final | 313 | replay | 51.17% | 128 | 1536 | 192 |
| arithmetic/final | 313 | uncertainty | 92.38% | 128 | 1536 | 192 |
| arithmetic/final | 313 | uniform | 97.66% | 128 | 1536 | 192 |
| arithmetic/final | 317 | failure_guided | 95.31% | 128 | 1536 | 192 |
| arithmetic/final | 317 | fixed_curriculum | 85.16% | 128 | 1536 | 192 |
| arithmetic/final | 317 | frozen | 90.04% | 32 | 384 | 0 |
| arithmetic/final | 317 | history_guided | 88.09% | 128 | 1536 | 192 |
| arithmetic/final | 317 | replay | 50.59% | 128 | 1536 | 192 |
| arithmetic/final | 317 | uncertainty | 90.62% | 128 | 1536 | 192 |
| arithmetic/final | 317 | uniform | 96.48% | 128 | 1536 | 192 |
| arithmetic/final | 331 | failure_guided | 87.89% | 128 | 1536 | 192 |
| arithmetic/final | 331 | fixed_curriculum | 90.43% | 128 | 1536 | 192 |
| arithmetic/final | 331 | frozen | 90.43% | 32 | 384 | 0 |
| arithmetic/final | 331 | history_guided | 92.38% | 128 | 1536 | 192 |
| arithmetic/final | 331 | replay | 53.12% | 128 | 1536 | 192 |
| arithmetic/final | 331 | uncertainty | 97.07% | 128 | 1536 | 192 |
| arithmetic/final | 331 | uniform | 98.24% | 128 | 1536 | 192 |
| arithmetic/final | 337 | failure_guided | 94.73% | 128 | 1536 | 192 |
| arithmetic/final | 337 | fixed_curriculum | 97.27% | 128 | 1536 | 192 |
| arithmetic/final | 337 | frozen | 88.28% | 32 | 384 | 0 |
| arithmetic/final | 337 | history_guided | 93.36% | 128 | 1536 | 192 |
| arithmetic/final | 337 | replay | 49.61% | 128 | 1536 | 192 |
| arithmetic/final | 337 | uncertainty | 95.31% | 128 | 1536 | 192 |
| arithmetic/final | 337 | uniform | 94.73% | 128 | 1536 | 192 |
| arithmetic/final | 347 | failure_guided | 83.40% | 128 | 1536 | 192 |
| arithmetic/final | 347 | fixed_curriculum | 91.21% | 128 | 1536 | 192 |
| arithmetic/final | 347 | frozen | 98.44% | 32 | 384 | 0 |
| arithmetic/final | 347 | history_guided | 96.29% | 128 | 1536 | 192 |
| arithmetic/final | 347 | replay | 48.05% | 128 | 1536 | 192 |
| arithmetic/final | 347 | uncertainty | 94.14% | 128 | 1536 | 192 |
| arithmetic/final | 347 | uniform | 97.66% | 128 | 1536 | 192 |
| arithmetic/final | 349 | failure_guided | 92.97% | 128 | 1536 | 192 |
| arithmetic/final | 349 | fixed_curriculum | 95.90% | 128 | 1536 | 192 |
| arithmetic/final | 349 | frozen | 92.58% | 32 | 384 | 0 |
| arithmetic/final | 349 | history_guided | 97.07% | 128 | 1536 | 192 |
| arithmetic/final | 349 | replay | 52.15% | 128 | 1536 | 192 |
| arithmetic/final | 349 | uncertainty | 92.77% | 128 | 1536 | 192 |
| arithmetic/final | 349 | uniform | 95.51% | 128 | 1536 | 192 |
| arithmetic/final | 353 | failure_guided | 93.16% | 128 | 1536 | 192 |
| arithmetic/final | 353 | fixed_curriculum | 93.75% | 128 | 1536 | 192 |
| arithmetic/final | 353 | frozen | 82.03% | 32 | 384 | 0 |
| arithmetic/final | 353 | history_guided | 92.97% | 128 | 1536 | 192 |
| arithmetic/final | 353 | replay | 49.61% | 128 | 1536 | 192 |
| arithmetic/final | 353 | uncertainty | 89.84% | 128 | 1536 | 192 |
| arithmetic/final | 353 | uniform | 93.16% | 128 | 1536 | 192 |
| arithmetic/final | 359 | failure_guided | 85.74% | 128 | 1536 | 192 |
| arithmetic/final | 359 | fixed_curriculum | 90.43% | 128 | 1536 | 192 |
| arithmetic/final | 359 | frozen | 87.70% | 32 | 384 | 0 |
| arithmetic/final | 359 | history_guided | 89.26% | 128 | 1536 | 192 |
| arithmetic/final | 359 | replay | 70.90% | 128 | 1536 | 192 |
| arithmetic/final | 359 | uncertainty | 90.82% | 128 | 1536 | 192 |
| arithmetic/final | 359 | uniform | 93.95% | 128 | 1536 | 192 |
| boolean_programs/final | 307 | failure_guided | 64.83% | 128 | 1536 | 192 |
| boolean_programs/final | 307 | fixed_curriculum | 57.24% | 128 | 1536 | 192 |
| boolean_programs/final | 307 | frozen | 71.03% | 32 | 384 | 0 |
| boolean_programs/final | 307 | history_guided | 68.97% | 128 | 1536 | 192 |
| boolean_programs/final | 307 | replay | 51.72% | 128 | 1536 | 192 |
| boolean_programs/final | 307 | uncertainty | 63.45% | 128 | 1536 | 192 |
| boolean_programs/final | 307 | uniform | 64.14% | 128 | 1536 | 192 |
| boolean_programs/composition | 307 | failure_guided | 58.68% | 128 | 1536 | 192 |
| boolean_programs/composition | 307 | fixed_curriculum | 63.54% | 128 | 1536 | 192 |
| boolean_programs/composition | 307 | frozen | 46.53% | 32 | 384 | 0 |
| boolean_programs/composition | 307 | history_guided | 62.85% | 128 | 1536 | 192 |
| boolean_programs/composition | 307 | replay | 51.39% | 128 | 1536 | 192 |
| boolean_programs/composition | 307 | uncertainty | 61.81% | 128 | 1536 | 192 |
| boolean_programs/composition | 307 | uniform | 63.54% | 128 | 1536 | 192 |
| boolean_programs/final | 311 | failure_guided | 62.07% | 128 | 1536 | 192 |
| boolean_programs/final | 311 | fixed_curriculum | 63.45% | 128 | 1536 | 192 |
| boolean_programs/final | 311 | frozen | 59.31% | 32 | 384 | 0 |
| boolean_programs/final | 311 | history_guided | 62.07% | 128 | 1536 | 192 |
| boolean_programs/final | 311 | replay | 49.66% | 128 | 1536 | 192 |
| boolean_programs/final | 311 | uncertainty | 73.10% | 128 | 1536 | 192 |
| boolean_programs/final | 311 | uniform | 67.59% | 128 | 1536 | 192 |
| boolean_programs/composition | 311 | failure_guided | 67.36% | 128 | 1536 | 192 |
| boolean_programs/composition | 311 | fixed_curriculum | 55.90% | 128 | 1536 | 192 |
| boolean_programs/composition | 311 | frozen | 57.64% | 32 | 384 | 0 |
| boolean_programs/composition | 311 | history_guided | 57.64% | 128 | 1536 | 192 |
| boolean_programs/composition | 311 | replay | 57.99% | 128 | 1536 | 192 |
| boolean_programs/composition | 311 | uncertainty | 62.15% | 128 | 1536 | 192 |
| boolean_programs/composition | 311 | uniform | 68.06% | 128 | 1536 | 192 |
| boolean_programs/final | 313 | failure_guided | 66.90% | 128 | 1536 | 192 |
| boolean_programs/final | 313 | fixed_curriculum | 63.45% | 128 | 1536 | 192 |
| boolean_programs/final | 313 | frozen | 70.34% | 32 | 384 | 0 |
| boolean_programs/final | 313 | history_guided | 60.00% | 128 | 1536 | 192 |
| boolean_programs/final | 313 | replay | 67.59% | 128 | 1536 | 192 |
| boolean_programs/final | 313 | uncertainty | 68.28% | 128 | 1536 | 192 |
| boolean_programs/final | 313 | uniform | 71.03% | 128 | 1536 | 192 |
| boolean_programs/composition | 313 | failure_guided | 65.97% | 128 | 1536 | 192 |
| boolean_programs/composition | 313 | fixed_curriculum | 59.03% | 128 | 1536 | 192 |
| boolean_programs/composition | 313 | frozen | 57.64% | 32 | 384 | 0 |
| boolean_programs/composition | 313 | history_guided | 58.68% | 128 | 1536 | 192 |
| boolean_programs/composition | 313 | replay | 54.86% | 128 | 1536 | 192 |
| boolean_programs/composition | 313 | uncertainty | 67.36% | 128 | 1536 | 192 |
| boolean_programs/composition | 313 | uniform | 61.11% | 128 | 1536 | 192 |
| boolean_programs/final | 317 | failure_guided | 69.66% | 128 | 1536 | 192 |
| boolean_programs/final | 317 | fixed_curriculum | 66.90% | 128 | 1536 | 192 |
| boolean_programs/final | 317 | frozen | 68.97% | 32 | 384 | 0 |
| boolean_programs/final | 317 | history_guided | 71.03% | 128 | 1536 | 192 |
| boolean_programs/final | 317 | replay | 56.55% | 128 | 1536 | 192 |
| boolean_programs/final | 317 | uncertainty | 69.66% | 128 | 1536 | 192 |
| boolean_programs/final | 317 | uniform | 66.21% | 128 | 1536 | 192 |
| boolean_programs/composition | 317 | failure_guided | 62.15% | 128 | 1536 | 192 |
| boolean_programs/composition | 317 | fixed_curriculum | 55.56% | 128 | 1536 | 192 |
| boolean_programs/composition | 317 | frozen | 58.33% | 32 | 384 | 0 |
| boolean_programs/composition | 317 | history_guided | 65.28% | 128 | 1536 | 192 |
| boolean_programs/composition | 317 | replay | 52.78% | 128 | 1536 | 192 |
| boolean_programs/composition | 317 | uncertainty | 54.86% | 128 | 1536 | 192 |
| boolean_programs/composition | 317 | uniform | 59.03% | 128 | 1536 | 192 |
| boolean_programs/final | 331 | failure_guided | 64.14% | 128 | 1536 | 192 |
| boolean_programs/final | 331 | fixed_curriculum | 62.07% | 128 | 1536 | 192 |
| boolean_programs/final | 331 | frozen | 60.69% | 32 | 384 | 0 |
| boolean_programs/final | 331 | history_guided | 67.59% | 128 | 1536 | 192 |
| boolean_programs/final | 331 | replay | 60.69% | 128 | 1536 | 192 |
| boolean_programs/final | 331 | uncertainty | 61.38% | 128 | 1536 | 192 |
| boolean_programs/final | 331 | uniform | 65.52% | 128 | 1536 | 192 |
| boolean_programs/composition | 331 | failure_guided | 61.46% | 128 | 1536 | 192 |
| boolean_programs/composition | 331 | fixed_curriculum | 53.12% | 128 | 1536 | 192 |
| boolean_programs/composition | 331 | frozen | 53.47% | 32 | 384 | 0 |
| boolean_programs/composition | 331 | history_guided | 61.11% | 128 | 1536 | 192 |
| boolean_programs/composition | 331 | replay | 58.68% | 128 | 1536 | 192 |
| boolean_programs/composition | 331 | uncertainty | 49.31% | 128 | 1536 | 192 |
| boolean_programs/composition | 331 | uniform | 60.42% | 128 | 1536 | 192 |
| boolean_programs/final | 337 | failure_guided | 70.34% | 128 | 1536 | 192 |
| boolean_programs/final | 337 | fixed_curriculum | 65.52% | 128 | 1536 | 192 |
| boolean_programs/final | 337 | frozen | 62.76% | 32 | 384 | 0 |
| boolean_programs/final | 337 | history_guided | 64.14% | 128 | 1536 | 192 |
| boolean_programs/final | 337 | replay | 44.83% | 128 | 1536 | 192 |
| boolean_programs/final | 337 | uncertainty | 60.69% | 128 | 1536 | 192 |
| boolean_programs/final | 337 | uniform | 64.83% | 128 | 1536 | 192 |
| boolean_programs/composition | 337 | failure_guided | 64.58% | 128 | 1536 | 192 |
| boolean_programs/composition | 337 | fixed_curriculum | 52.43% | 128 | 1536 | 192 |
| boolean_programs/composition | 337 | frozen | 63.89% | 32 | 384 | 0 |
| boolean_programs/composition | 337 | history_guided | 63.54% | 128 | 1536 | 192 |
| boolean_programs/composition | 337 | replay | 53.82% | 128 | 1536 | 192 |
| boolean_programs/composition | 337 | uncertainty | 57.99% | 128 | 1536 | 192 |
| boolean_programs/composition | 337 | uniform | 63.89% | 128 | 1536 | 192 |
| boolean_programs/final | 347 | failure_guided | 62.07% | 128 | 1536 | 192 |
| boolean_programs/final | 347 | fixed_curriculum | 63.45% | 128 | 1536 | 192 |
| boolean_programs/final | 347 | frozen | 60.69% | 32 | 384 | 0 |
| boolean_programs/final | 347 | history_guided | 60.69% | 128 | 1536 | 192 |
| boolean_programs/final | 347 | replay | 53.10% | 128 | 1536 | 192 |
| boolean_programs/final | 347 | uncertainty | 61.38% | 128 | 1536 | 192 |
| boolean_programs/final | 347 | uniform | 64.14% | 128 | 1536 | 192 |
| boolean_programs/composition | 347 | failure_guided | 56.25% | 128 | 1536 | 192 |
| boolean_programs/composition | 347 | fixed_curriculum | 50.35% | 128 | 1536 | 192 |
| boolean_programs/composition | 347 | frozen | 63.19% | 32 | 384 | 0 |
| boolean_programs/composition | 347 | history_guided | 59.38% | 128 | 1536 | 192 |
| boolean_programs/composition | 347 | replay | 64.58% | 128 | 1536 | 192 |
| boolean_programs/composition | 347 | uncertainty | 55.21% | 128 | 1536 | 192 |
| boolean_programs/composition | 347 | uniform | 60.76% | 128 | 1536 | 192 |
| boolean_programs/final | 349 | failure_guided | 71.03% | 128 | 1536 | 192 |
| boolean_programs/final | 349 | fixed_curriculum | 70.34% | 128 | 1536 | 192 |
| boolean_programs/final | 349 | frozen | 73.10% | 32 | 384 | 0 |
| boolean_programs/final | 349 | history_guided | 67.59% | 128 | 1536 | 192 |
| boolean_programs/final | 349 | replay | 60.00% | 128 | 1536 | 192 |
| boolean_programs/final | 349 | uncertainty | 74.48% | 128 | 1536 | 192 |
| boolean_programs/final | 349 | uniform | 58.62% | 128 | 1536 | 192 |
| boolean_programs/composition | 349 | failure_guided | 57.99% | 128 | 1536 | 192 |
| boolean_programs/composition | 349 | fixed_curriculum | 58.68% | 128 | 1536 | 192 |
| boolean_programs/composition | 349 | frozen | 53.82% | 32 | 384 | 0 |
| boolean_programs/composition | 349 | history_guided | 64.93% | 128 | 1536 | 192 |
| boolean_programs/composition | 349 | replay | 62.85% | 128 | 1536 | 192 |
| boolean_programs/composition | 349 | uncertainty | 58.33% | 128 | 1536 | 192 |
| boolean_programs/composition | 349 | uniform | 50.35% | 128 | 1536 | 192 |
| boolean_programs/final | 353 | failure_guided | 69.66% | 128 | 1536 | 192 |
| boolean_programs/final | 353 | fixed_curriculum | 62.76% | 128 | 1536 | 192 |
| boolean_programs/final | 353 | frozen | 70.34% | 32 | 384 | 0 |
| boolean_programs/final | 353 | history_guided | 71.72% | 128 | 1536 | 192 |
| boolean_programs/final | 353 | replay | 53.79% | 128 | 1536 | 192 |
| boolean_programs/final | 353 | uncertainty | 59.31% | 128 | 1536 | 192 |
| boolean_programs/final | 353 | uniform | 61.38% | 128 | 1536 | 192 |
| boolean_programs/composition | 353 | failure_guided | 60.07% | 128 | 1536 | 192 |
| boolean_programs/composition | 353 | fixed_curriculum | 63.19% | 128 | 1536 | 192 |
| boolean_programs/composition | 353 | frozen | 60.76% | 32 | 384 | 0 |
| boolean_programs/composition | 353 | history_guided | 63.54% | 128 | 1536 | 192 |
| boolean_programs/composition | 353 | replay | 50.00% | 128 | 1536 | 192 |
| boolean_programs/composition | 353 | uncertainty | 68.75% | 128 | 1536 | 192 |
| boolean_programs/composition | 353 | uniform | 61.11% | 128 | 1536 | 192 |
| boolean_programs/final | 359 | failure_guided | 56.55% | 128 | 1536 | 192 |
| boolean_programs/final | 359 | fixed_curriculum | 48.97% | 128 | 1536 | 192 |
| boolean_programs/final | 359 | frozen | 61.38% | 32 | 384 | 0 |
| boolean_programs/final | 359 | history_guided | 62.76% | 128 | 1536 | 192 |
| boolean_programs/final | 359 | replay | 54.48% | 128 | 1536 | 192 |
| boolean_programs/final | 359 | uncertainty | 63.45% | 128 | 1536 | 192 |
| boolean_programs/final | 359 | uniform | 57.93% | 128 | 1536 | 192 |
| boolean_programs/composition | 359 | failure_guided | 62.15% | 128 | 1536 | 192 |
| boolean_programs/composition | 359 | fixed_curriculum | 55.90% | 128 | 1536 | 192 |
| boolean_programs/composition | 359 | frozen | 47.22% | 32 | 384 | 0 |
| boolean_programs/composition | 359 | history_guided | 70.14% | 128 | 1536 | 192 |
| boolean_programs/composition | 359 | replay | 50.00% | 128 | 1536 | 192 |
| boolean_programs/composition | 359 | uncertainty | 58.33% | 128 | 1536 | 192 |
| boolean_programs/composition | 359 | uniform | 62.85% | 128 | 1536 | 192 |

## Limits and interpretation

All trained arms match feedback queries, SGD updates, and candidate-attempt counts. Replay uses fewer unique examples; selected repeats are rechecked rather than passed off as new labels. Initial labels and their checks are shared across arms, while ledgers allocate that shared cost to each comparison arm.
Candidate proposal counts and elapsed times vary and are recorded in the training artifacts. Complete compute is not matched. Generator-side Boolean truth-table canonicalization is dataset preparation, not learner feedback; its work is outside the training-label ledger.
Boolean final and composition pools are tiny and shared across seeds. Seed bootstrap intervals are conditional on these public synthetic task families, not independent domains or real-world generalization. Primary comparisons were specified before final evaluation; other controls are exploratory without multiplicity-adjusted significance claims.
The composition stress test shifts both syntax and truth functions. Any drop cannot be causally attributed to syntax alone. A 53-input MLP is a limited baseline; poor transfer can reflect the representation or model as well as the curriculum.
Development and final partitions are namespaced separately from v0.1; their task family was already known. The final evaluator checks hashes, budgets, split commitments, and key overlap, but these are local integrity checks rather than protection from a malicious experimenter.
No superiority is presumed. Negative gains, regressions, all seeds, and all registered policies are included. This bounded milestone does not by itself pass the broader phase-2 generalization gate.
