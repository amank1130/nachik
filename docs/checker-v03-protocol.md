# Checker-only v03 protocol

Registered before the final run on December 13, 2026. No tuning after final evaluation.

Question: can learning only from accepted self-proposals beat a frozen model and
the identical algorithm receiving independent fair coin-flip feedback?

This is a local synthetic mechanism test, not a Tock implementation. Pair two
Boolean-program tasks from the existing semantic partition. The answer is a
four-way category combining their two output bits. Both constituents stay inside
one split. Raw syntax/input features only reach the learner; no semantic keys,
answers, interpreters, or split-selection routines reach the learner API.
Preparation and evaluation remain trusted harness operations in the same Python
process; this is not an adversarial security sandbox. The paired public finite
pool and existing task family are known to us from prior milestones.

The student has two random 106-input, 16-hidden-unit neural networks. It samples
an answer from its factorized distribution, with 30% uniform exploration, and
trains on its own proposed bits only when feedback accepts them. A rejection
causes no update; it is never inverted into an answer. Learning rate 0.03, one
SGD update per network per accepted proposal. No warm-start labels or pretrained
weights. The learner cannot call a correct-answer API.

Ten seeds: 401, 409, 419, 421, 431, 433, 439, 443, 449, 457. Each real and coin-flip
arm gets exactly 2,048 queries on the same random-with-replacement task schedule,
from identical initial weights. Coin flips replace checker results, independently
of task/candidate; the random streams for proposals, updates, and feedback are
separate. Frozen gets zero training queries. Query counts match, but accepted
updates and wall-clock compute need not match. Every proposal and feedback bit,
final state, source/protocol hashes, configuration and artifact digest are saved.

Training writes no final metrics. A separate evaluator audits budgets, feedback,
state update counts, frozen initialization, and artifact/source hashes before
evaluating all 145 final and 288 composition pairs. Composition changes syntax
and truth functions together. Report all arms, per-seed scores, mean adjusted
gain = real minus max(frozen, coin flip), and a paired-seed percentile bootstrap
(10,000 resamples, seed 991). The CI is conditional on the fixed task pool.
There is no efficacy threshold required for publication. A new-process replay
must reproduce training and evaluation bytes. Tests cover feedback-only targets,
invalid feedback, budgets, stream independence, leakage, tampering, no-fit
evaluation, and reproducibility.

Still needed for contest compliance: actual official checker/API, Tock tasks,
contest entry packaging and size/information audits, official hardware/time
limits, and organizer acceptance. Synthetic coin-flip accuracy need not be zero;
therefore this run cannot meet the From Zero Tock certification condition.
