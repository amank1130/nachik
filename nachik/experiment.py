"""Matched-budget, paired-seed curriculum experiment with auditable splits."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import statistics

from .domain import Task, checked_answer, fingerprint, propose, uniform_tasks
from .learner import Learner, evaluate


DEFAULT_CONFIG = {
    "seeds": [17, 29, 43, 71, 101], "initial_examples": 128,
    "rounds": 8, "batch_size": 64, "epochs": 12,
    "learning_rate": 0.15, "test_size": 1024,
    "failure_fraction": 0.5, "failure_bank_size": 256,
    "operand_radius": 8, "threshold_radius": 12,
}


def validate_config(config):
    if set(config) != set(DEFAULT_CONFIG):
        raise ValueError("Configuration keys must match the registered schema")
    for field in ("initial_examples", "rounds", "batch_size", "epochs", "test_size",
                  "failure_bank_size", "operand_radius", "threshold_radius"):
        if type(config[field]) is not int or config[field] <= 0:
            raise ValueError(f"{field} must be a positive integer")
    if not isinstance(config["seeds"], list) or not config["seeds"]:
        raise ValueError("At least one seed is required")
    if any(type(s) is not int for s in config["seeds"]) or len(set(config["seeds"])) != len(config["seeds"]):
        raise ValueError("Seeds must be unique integers")
    if not 0 <= config["failure_fraction"] <= 1 or not 0 < config["learning_rate"] <= 1:
        raise ValueError("Invalid fraction or learning rate")
    if config["initial_examples"] + config["rounds"] * config["batch_size"] > 100000:
        raise ValueError("Prototype label budget exceeds safety cap")


def batch(rng, count, seen, failures, config, policy):
    tasks, targeted = [], 0
    for _ in range(count * 1000):
        local = policy == "failure_guided" and failures and rng.random() < config["failure_fraction"]
        if local:
            anchor = rng.choice(failures)
            radius, tradius = config["operand_radius"], config["threshold_radius"]
            task = Task(max(0, min(99, anchor.a + rng.randint(-radius, radius))),
                        max(0, min(99, anchor.b + rng.randint(-radius, radius))),
                        max(0, min(198, anchor.threshold + rng.randint(-tradius, tradius))))
        else:
            task = propose(rng)
        if task.split == "train" and task.key not in seen:
            seen.add(task.key)
            tasks.append(task)
            targeted += int(bool(local))
            if len(tasks) == count:
                return tasks, targeted
    raise RuntimeError("Could not fill curriculum batch")


def seed_run(seed, config):
    # Commit the test fingerprint before training; no model or curriculum gets tests.
    tests = uniform_tasks(Random(seed + 100000), config["test_size"], "test")
    test_commitment = fingerprint(tests)
    initial = uniform_tasks(Random(seed + 200000), config["initial_examples"], "train")
    initial_examples = [(task, checked_answer(task)) for task in initial]
    start = Learner(seed)
    start.fit(initial_examples, config["epochs"], config["learning_rate"], Random(seed + 300000))
    start_state = start.state()
    trained, traces = {}, []
    for policy in ("uniform", "failure_guided"):
        model = deepcopy(start)
        seen = {task.key for task in initial}
        train_tasks = initial[:]
        failures = [task for task, y in initial_examples if model.predict(task) != y]
        sampler, optimizer = Random(seed + 400000), Random(seed + 500000)
        rounds = []
        for round_id in range(config["rounds"]):
            tasks, targeted = batch(sampler, config["batch_size"], seen, failures, config, policy)
            examples = []
            mistakes = {"false_positive": 0, "false_negative": 0}
            for task in tasks:
                p, prediction = model.probability(task), model.predict(task)
                answer = checked_answer(task)
                failed = prediction != answer
                if failed:
                    failures.append(task)
                    mistakes["false_positive" if prediction else "false_negative"] += 1
                examples.append((task, answer))
                traces.append({"seed": seed, "policy": policy, "round": round_id + 1,
                               "task": {"a": task.a, "b": task.b, "threshold": task.threshold},
                               "task_key": task.key, "prediction_before_learning": prediction,
                               "probability_before_learning": p, "verified_answer": answer,
                               "failed": failed})
            failures = failures[-config["failure_bank_size"]:]
            model.fit(examples, config["epochs"], config["learning_rate"], optimizer)
            train_tasks.extend(tasks)
            rounds.append({"round": round_id + 1, "targeted_examples": targeted,
                           "mistakes_before_learning": mistakes,
                           "labels_so_far": len(train_tasks), "updates_so_far": model.updates})
        if {t.key for t in train_tasks} & {t.key for t in tests}:
            raise RuntimeError("Train/test contamination")
        trained[policy] = {"model": model, "rounds": rounds,
                           "train_fingerprint": fingerprint(train_tasks),
                           "labels": len(train_tasks), "updates": model.updates}
    if start.state() != start_state:
        raise RuntimeError("Frozen baseline was mutated")
    if trained["uniform"]["labels"] != trained["failure_guided"]["labels"] or trained["uniform"]["updates"] != trained["failure_guided"]["updates"]:
        raise RuntimeError("Unmatched learning budgets")
    # Evaluate only after all learning. The answers go to the evaluator, not fit().
    test_examples = [(task, checked_answer(task)) for task in tests]
    arms = {"frozen": {"metrics": evaluate(start, test_examples), "state": start_state,
                       "labels": len(initial), "updates": start.updates}}
    for policy, result in trained.items():
        model = result.pop("model")
        arms[policy] = {**result, "metrics": evaluate(model, test_examples), "state": model.state()}
    return {"seed": seed, "test_fingerprint_before_training": test_commitment,
            "initial_train_fingerprint": fingerprint(initial), "arms": arms,
            "train_test_overlap": 0, "verifier_disagreements": 0}, traces


def run_experiment(config):
    validate_config(config)
    results, traces = [], []
    for seed in config["seeds"]:
        result, trace = seed_run(seed, config)
        results.append(result)
        traces.extend(trace)
    summary = {}
    for arm in ("frozen", "uniform", "failure_guided"):
        values = [r["arms"][arm]["metrics"]["accuracy"] for r in results]
        summary[arm] = {"mean_accuracy": statistics.mean(values), "min_accuracy": min(values),
                        "max_accuracy": max(values),
                        "std_accuracy": statistics.stdev(values) if len(values) > 1 else 0}
    deltas = [r["arms"]["failure_guided"]["metrics"]["accuracy"] - r["arms"]["uniform"]["metrics"]["accuracy"] for r in results]
    return {"schema_version": 1, "config": config,
            "config_sha256": sha256(json.dumps(config, sort_keys=True).encode()).hexdigest(),
            "domain": "two-integer sum versus threshold, binary classification",
            "learning": "logistic regression; SGD changes three weights and one bias",
            "contest_compliance": "unverified", "seeds": results, "summary": summary,
            "mean_paired_gain_over_uniform": statistics.mean(deltas),
            "positive_gain_seeds": sum(d > 0 for d in deltas)}, traces


def markdown_report(result):
    lines = ["# Nachik prototype 0.1 — experiment results", "",
             "Offline systems-validation experiment; not a contest result or LLM benchmark.", "",
             "| Seed | Frozen | Uniform practice | Failure-guided practice | Gain vs uniform |",
             "|---|---:|---:|---:|---:|"]
    for row in result["seeds"]:
        scores = [row["arms"][a]["metrics"]["accuracy"] for a in ("frozen", "uniform", "failure_guided")]
        lines.append(f"| {row['seed']} | {scores[0]:.2%} | {scores[1]:.2%} | {scores[2]:.2%} | {(scores[2]-scores[1])*100:+.2f} pp |")
    summary = result["summary"]
    lines.extend(["", f"Mean paired gain over uniform: **{result['mean_paired_gain_over_uniform']*100:+.2f} percentage points**.",
                  f"Positive gain in {result['positive_gain_seeds']}/{len(result['seeds'])} seeds.", "",
                  "| Arm | Mean accuracy | Across-seed standard deviation |",
                  "|---|---:|---:|"])
    for arm, metrics in summary.items():
        lines.append(f"| {arm} | {metrics['mean_accuracy']:.2%} | {metrics['std_accuracy']*100:.2f} pp |")
    config = result["config"]
    labels = config["initial_examples"] + config["rounds"] * config["batch_size"]
    lines.extend(["", "## Interpretation and limits", "",
                  f"Each trained arm receives {labels} unique labeled tasks and {labels*config['epochs']} SGD updates per seed. The frozen arm retains the initial {config['initial_examples']} examples' training.",
                  f"Each seed uses {config['test_size']} reserved test tasks, evaluated after learning; fingerprints are committed before training. Swapped operands share one split key.",
                  "The learner receives only normalized operands and threshold; arithmetic answers are supplied by a separate checker. No external model, API, retrieval store, or pretrained weights are used.",
                  "Verifier audit calls are counted separately from learner label budgets: each unique training task is checked once per arm, test answers once per seed. Generator and verifier share the domain specification, but use different addition implementations.",
                  "The domain is intentionally simple and linearly separable. The curriculum heuristics, task representation, and verifier are hand-designed. This does not demonstrate autonomous discovery, broad reasoning, or improvement in a language model.",
                  "Seeds sample the same synthetic domain and may share test tasks across seeds; they are not independent real-world benchmarks. No significance claim is made from these few seeds.",
                  "Configuration was fixed before this run; the test split is public deterministic software, not a secret official contest test. Reading the result spends this local evaluation: future tuning needs a separately versioned final evaluation.",
                  "A positive result supports this narrow pipeline; a negative result means failure guidance did not beat random practice under this configuration. Both are publishable observations.", "",
                  "## Configuration", "", "```json", json.dumps(config, indent=2), "```", ""])
    return "\n".join(lines)
