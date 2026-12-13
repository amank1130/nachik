# Checker-only v03: local synthetic results

Four-answer paired Boolean tasks; these are not official contest scores.

| Split | Frozen | Real checker | Coin flip | Adjusted gain | 95% paired-seed CI |
|---|---:|---:|---:|---:|---:|
| final | 25.52% | 44.90% | 26.69% | +15.45 pp | [+12.21, +18.14] pp |
| composition | 26.70% | 30.03% | 23.85% | +2.08 pp | [-0.94, +5.17] pp |

Adjusted gain is real minus max(frozen, coin flip), computed per seed.
CI resamples seeds on this fixed public task pool; it is not a task-population CI.
Real/coin arms match query budgets and task schedules; accepted-update counts differ.
The coin-flip arm is not required to score zero on this synthetic domain.
