# Milestone 2: cross-domain curriculum controls

Protocol `nachik-milestone2-v02`, December 13, 2026. This contract precedes the final experiment. No efficacy threshold is required to report results. All policies, seeds, and outcomes will be retained.

## Question and scope

Does the apparent advantage of failure-guided practice survive a nonlinear Boolean-program domain and alternative task-selection controls? This milestone implements the next bounded part of phase 2, not the entire phase-2 gate or an LLM experiment.

## Domains

- **Arithmetic:** the existing sum/threshold problem, with a new namespaced train/development/final split. Logistic-regression student, learning rate 0.15. Version-0.1 test scores are not used as development feedback here. The new partitions are not guaranteed disjoint from old v0.1 questions; the old study already exposed the task family.
- **Boolean programs:** evaluate four input bits under three AND/OR/XOR operators in left-associated or balanced syntax. A 53-input, 16-hidden-unit tanh network learns from raw bits and positional one-hot program tokens. The solver receives no truth table, symbolic evaluator, solved intermediate values, or label feature.
- **Composition stress test:** right-associated Boolean programs whose truth functions do not occur under either training grammar. It tests both syntax and function shift, so a drop cannot be attributed to syntax alone. Equivalent right-associated functions are excluded. This is a compositional stress test, not a claim to have isolated composition as a causal factor.

Boolean programs with identical complete truth tables and the same input bits have a shared canonical key. This prevents equivalent expressions, including associative variants, crossing splits. Truth-table canonicalization is generator-side dataset preparation; the canonical key is never a learner feature. There are 439 train, 136 development, 145 final, and 288 composition questions after canonicalization. These small public finite pools are not secret benchmarks.

## Controls and budgets

Six trained policies start from the same warm-start model within each domain and seed. A frozen warm-start reference is also retained.

| Policy | Selection rule |
|---|---|
| Uniform | Random selection from fresh uniform candidates |
| Failure-guided | Half the proposed candidates mutate verified historical mistakes; select randomly |
| Uncertainty | Uniform candidate pool; select probabilities nearest 0.5 without looking at labels |
| Replay | Propose historical mistakes with replacement; revalidate selected questions; fallback to uniform when no errors exist |
| History-guided | Same local mutation mechanism as failure guidance, using ordinary labeled history rather than only mistakes |
| Fixed curriculum | Uniform candidates selected by a predeclared progression of input-based difficulty; no answer-based difficulty |

Each trained arm gets 32 initial feedback labels, four rounds of 24 selected labels, and 12 SGD epochs per batch: **128 label calls and 1,536 updates**. Each round scores exactly 48 candidates before selecting 24: **192 candidate attempts** after the shared initial training. Label calls and updates match, but unique examples do not match for replay. We report replay's repeated questions rather than relabeling them as new data. Uncertainty and other policies all score the full candidate pool, so their inference-attempt budgets match. Proposal rejection counts and elapsed time are recorded; total compute is not asserted equal across domains or methods.

Guided mutation probability 0.5; failure/history bank size 128. Arithmetic radii remain 8 for operands and 12 for threshold. Boolean mutation flips one input bit or changes one operator. Candidate generation does not read labels of unselected examples. Checker feedback is requested only after selection. Every selected task is independently verified and audited against generator semantics. Any disagreement aborts.

## Development and final evaluation

1. Run integrity tests and development seeds **211, 223, 227**. Development reports only the development partition, never final or composition metrics.
2. Commit the tested implementation and registered configuration before final training/evaluation. Freeze that source fingerprint for the final experiment.
3. Final seeds: **307, 311, 313, 317, 331, 337, 347, 349, 353, 359**.
4. The `train` command saves models, selected-task traces, candidate decisions, cost ledgers, and pretraining evaluation fingerprints, but no final accuracy.
5. A separate `evaluate` command loads those models and verifies their source/config/artifact hashes before touching the final and composition questions. It cannot call training or select tasks.
6. Final arithmetic uses 512 reserved questions per seed; Boolean final uses its entire 145-question pool, and composition uses all 288 questions. Test sets are shared across policies within each seed. No policy selection, hyperparameter adjustment, or seed dropping after final metrics are seen.

The development run checks feasibility and correctness, not a contest score. Any implementation bug fixes and departures from the contract will be documented before final evaluation. Original historical runs are never overwritten.

## Measures and interpretation

Primary comparison: paired failure-guided minus uniform final accuracy, reported separately for both domains. Report every policy's per-seed accuracy, log loss, Brier score, candidate attempts, independent feedback queries, unique labels, updates, errors, and proposal counts. Report Boolean composition accuracy and its gap from the frozen reference.

Use a deterministic 10,000-resample paired seed bootstrap for a 95% percentile interval on the primary mean difference. This describes variation across training seeds conditional on these small synthetic domains; it does not quantify transfer to real tasks or independent domains. Other controls are exploratory, without multiple-comparison-adjusted significance claims.

A negative result or composition regression is evidence against the current method's breadth and must appear in the summary. Do not claim a generally superior curriculum, general reasoning, autonomous research, or contest compliance. Further phase-2 work still includes additional domains, richer structural holdouts, more independent validation, and eventually an appropriate LLM adapter.

## Verification requirements

- Exhaustive independent Boolean evaluator/generator agreement for all 1,296 raw programs and assignments, plus hand-calculated truth-table fixtures.
- Full semantic train/development/final/composition key disjointness and held-out-function exclusion.
- Student gradient finite-difference check and a nonlinear learning sanity check.
- Corrupted checker injection must fail closed, and non-training tasks must be rejected by the training interface.
- Equal label, update, and candidate-attempt budgets; replay counted honestly; no selected labels from unselected candidates.
- Model serialization round-trip and hash-tampering rejection.
- Fresh-process final rerun must reproduce deterministic training artifacts and evaluation results; elapsed time is excluded from exact comparisons.

No paid services, model downloads, external contact, or contest entry are needed for this milestone.
