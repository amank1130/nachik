# Prototype 0.1 completion record

Date: December 13, 2026. Scope: the first independent, offline Nachik prototype.

Historical record: the bullets below describe prototype 0.1 at completion. For subsequent rule verification, preliminary submission, checker-only learning and controls, see [current contest status](contest-verification.md) and [v03 findings](checker-v03-results.md).

- Contest verification attempted through official pages, exact searches, alternate URL forms, and a local HTTPS request. Self-Teacher requirements remain unverified; see the evidence matrix.
- Concrete research and implementation plan saved before the first full run.
- A working Python 3.13.14 runtime was located. No packages installed, network models downloaded, or paid APIs called.
- Implemented task generation, independent arithmetic verification, trainable numerical weights, failure-guided new practice, equal-budget random-practice control, and frozen baseline.
- Seven integrity tests passed, including operand/boundary verification, random verifier agreement, swapped-operand split integrity, invalid input rejection, actual learning, deterministic reproduction, and budget checks.
- Five-seed experiment completed: frozen 96.48%, uniform 97.58%, failure-guided 98.71% mean accuracy. Gain over uniform: +1.13 percentage points; 4/5 seeds positive, 1/5 negative.
- Training arms each used 640 unique labels and 7,680 SGD updates per seed, evaluated on 1,024 reserved questions. No train/test key overlap or verifier disagreements were observed in completed runs. Runtime assertions abort instead of reporting success if these conditions fail.
- A fresh-process rerun into `runs/reproduction-01` reproduced `results.json`, `practice.jsonl`, and `report.md` byte for byte. Runtime manifests differ because elapsed time varies.
- Original run artifacts retain source/config hashes, full practice traces, model states, per-seed scores, and artifact hashes. No test-driven retuning was done after this recorded result.
- The prototype was built in a dedicated source tree without importing unrelated private project material. The subsequent source release uses the MIT License. No organizer has been contacted or entry submitted.

## What is complete

The first prototype and its experimental infrastructure are complete and reproducible. The source is packaged with the brand rationale, abstract mascot, plan, tests, run instructions, and recorded first-run results.

## What is not established

The method is a simple hand-designed curriculum for a linear classifier on one synthetic arithmetic family. It is not a language model, autonomous researcher, broad self-learning system, or certified contest entry. Five same-domain seeds do not establish a statistically significant general advantage.

## Next implementation milestone

Add a second, structurally different mechanically checked domain and a development/evaluation separation for curriculum tuning. Add uncertainty and replay ablations before choosing a small language-model adapter. Resolve official contest requirements before a contest-specific adapter or submission.
