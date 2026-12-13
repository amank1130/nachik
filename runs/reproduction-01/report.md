# Nachik prototype 0.1 — experiment results

Offline systems-validation experiment; not a contest result or LLM benchmark.

| Seed | Frozen | Uniform practice | Failure-guided practice | Gain vs uniform |
|---|---:|---:|---:|---:|
| 17 | 95.90% | 98.24% | 98.44% | +0.20 pp |
| 29 | 95.41% | 97.36% | 97.95% | +0.59 pp |
| 43 | 96.29% | 97.07% | 99.22% | +2.15 pp |
| 71 | 96.19% | 99.02% | 98.93% | -0.10 pp |
| 101 | 98.63% | 96.19% | 99.02% | +2.83 pp |

Mean paired gain over uniform: **+1.13 percentage points**.
Positive gain in 4/5 seeds.

| Arm | Mean accuracy | Across-seed standard deviation |
|---|---:|---:|
| frozen | 96.48% | 1.25 pp |
| uniform | 97.58% | 1.09 pp |
| failure_guided | 98.71% | 0.51 pp |

## Interpretation and limits

Each trained arm receives 640 unique labeled tasks and 7680 SGD updates per seed. The frozen arm retains the initial 128 examples' training.
Each seed uses 1024 reserved test tasks, evaluated after learning; fingerprints are committed before training. Swapped operands share one split key.
The learner receives only normalized operands and threshold; arithmetic answers are supplied by a separate checker. No external model, API, retrieval store, or pretrained weights are used.
Verifier audit calls are counted separately from learner label budgets: each unique training task is checked once per arm, test answers once per seed. Generator and verifier share the domain specification, but use different addition implementations.
The domain is intentionally simple and linearly separable. The curriculum heuristics, task representation, and verifier are hand-designed. This does not demonstrate autonomous discovery, broad reasoning, or improvement in a language model.
Seeds sample the same synthetic domain and may share test tasks across seeds; they are not independent real-world benchmarks. No significance claim is made from these few seeds.
Configuration was fixed before this run; the test split is public deterministic software, not a secret official contest test. Reading the result spends this local evaluation: future tuning needs a separately versioned final evaluation.
A positive result supports this narrow pipeline; a negative result means failure guidance did not beat random practice under this configuration. Both are publishable observations.

## Configuration

```json
{
  "seeds": [
    17,
    29,
    43,
    71,
    101
  ],
  "initial_examples": 128,
  "rounds": 8,
  "batch_size": 64,
  "epochs": 12,
  "learning_rate": 0.15,
  "test_size": 1024,
  "failure_fraction": 0.5,
  "failure_bank_size": 256,
  "operand_radius": 8,
  "threshold_radius": 12
}
```
