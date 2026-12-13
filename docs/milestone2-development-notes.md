# Milestone 2 development record

December 13, 2026. Configuration: `configs/milestone2-v02.json`.

This record was written before final training/evaluation. See the later [completed findings](milestone2-results.md) for final outcomes and verification.

The protocol and settings were written before the development experiment. A serialization test detected that Boolean task tuples became lists on JSON reload, preventing an exact artifact round trip. The encoder was corrected to emit lists explicitly before the development experiment. No final experiment was run before that fix.

The development run uses only seeds 211, 223, and 227 and the development partition. It does not report final or composition metrics. Mean failure-guided minus uniform development accuracy was +2.99 percentage points for arithmetic and -2.78 points for Boolean programs. All controls and individual outcomes are retained in `runs/milestone2-v02-development`.

No hyperparameter, policy, seed, or budget was changed in response to those scores. The final experiment will keep all registered settings, even though development provides no evidence of a broad advantage. An additional test verifies that evaluation never calls either student's training routine and that a mismatched candidate budget fails closed.

The tested implementation, protocol, configuration, and development artifacts will be committed before final training and evaluation. The final report will reference that commit, retain negative outcomes, and distinguish the narrow milestone from the broader phase-2 gate.
