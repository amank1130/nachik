"""Separate development, training, and read-only evaluation commands for v0.2."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import platform
from random import Random
import statistics
import sys
import time

from .domain import fingerprint
from .domains_v02 import SPLIT_VERSION, get_domain, sample_partition
from .learner import evaluate
from .students_v02 import make_student, restore_student


POLICIES = ("uniform", "failure_guided", "uncertainty", "replay", "history_guided", "fixed_curriculum")
ROOT = Path(__file__).resolve().parent.parent
CONFIG_KEYS = {
    "protocol", "domains", "policies", "development_seeds", "final_seeds",
    "initial_examples", "rounds", "batch_size", "candidate_count", "epochs",
    "learning_rates", "hidden_units", "guided_fraction", "bank_size",
    "development_sizes", "final_sizes", "composition_size", "bootstrap_resamples",
}


def stable_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return sha256(stable_json(value).encode()).hexdigest()


def source_hashes():
    return {path.name: sha256(path.read_bytes()).hexdigest()
            for path in sorted((ROOT / "nachik").glob("*.py"))}


def protocol_hash():
    return sha256((ROOT / "docs/milestone2-protocol.md").read_bytes()).hexdigest()


def validate_config(config):
    if set(config) != CONFIG_KEYS or config["protocol"] != "nachik-milestone2-v02":
        raise ValueError("Unexpected v0.2 configuration schema")
    for field in ("initial_examples", "rounds", "batch_size", "candidate_count", "epochs",
                  "hidden_units", "bank_size", "composition_size", "bootstrap_resamples"):
        if type(config[field]) is not int or not 0 < config[field] <= 100000:
            raise ValueError(f"Invalid positive integer: {field}")
    if config["candidate_count"] < config["batch_size"]:
        raise ValueError("Candidate budget smaller than selected batch")
    for field, allowed in (("domains", ("arithmetic", "boolean_programs")), ("policies", POLICIES)):
        values = config[field]
        if not isinstance(values, list) or not values or len(values) != len(set(values)) or any(v not in allowed for v in values):
            raise ValueError(f"Invalid {field}")
    if not {"uniform", "failure_guided"} <= set(config["policies"]):
        raise ValueError("Primary comparison policies required")
    for field in ("development_seeds", "final_seeds"):
        seeds = config[field]
        if not isinstance(seeds, list) or not seeds or any(type(s) is not int for s in seeds) or len(seeds) != len(set(seeds)):
            raise ValueError("Seeds must be unique integers")
    if set(config["development_seeds"]) & set(config["final_seeds"]):
        raise ValueError("Development/final seed overlap")
    fraction = config["guided_fraction"]
    if type(fraction) not in (int, float) or not isfinite(fraction) or not 0 <= fraction <= 1:
        raise ValueError("Invalid guided fraction")
    for name in config["domains"]:
        rate = config["learning_rates"][name]
        if type(rate) not in (int, float) or not isfinite(rate) or not 0 < rate <= 1:
            raise ValueError("Invalid learning rate")
        for field in ("development_sizes", "final_sizes"):
            size = config[field][name]
            if type(size) is not int or not 0 < size <= 100000:
                raise ValueError("Invalid evaluation size")
    labels = config["initial_examples"] + config["rounds"] * config["batch_size"]
    if labels > 10000 or labels * config["epochs"] > 1000000:
        raise ValueError("Experiment exceeds local prototype budget cap")
    if "boolean_programs" in config["domains"]:
        pools = get_domain("boolean_programs").pools
        if labels + config["candidate_count"] > len(pools["train"]):
            raise ValueError("Boolean training budget exhausts unique candidate pool")
        for split, size in (("development", config["development_sizes"]["boolean_programs"]),
                            ("final", config["final_sizes"]["boolean_programs"]),
                            ("composition", config["composition_size"])):
            if size > len(pools[split]):
                raise ValueError("Evaluation exceeds finite Boolean pool")


def checked_training_feedback(domain, tasks):
    # Validate every partition before requesting even one feedback answer.
    if any(domain.split(task) != "train" for task in tasks):
        raise RuntimeError("Non-training task reached feedback interface")
    return [(task, domain.checked(task)) for task in tasks]


def candidate_pool(domain, rng, count, policy, seen, failures, history, config):
    pool, pool_keys, proposals, guided = [], set(), 0, 0
    while len(pool) < count:
        proposals += 1
        if proposals > count * 10000:
            raise RuntimeError("Candidate rejection budget exhausted")
        local = False
        if policy == "replay" and failures:
            task = rng.choice(failures)
        else:
            anchors = failures if policy == "failure_guided" else history if policy == "history_guided" else []
            local = bool(anchors) and rng.random() < config["guided_fraction"]
            task = domain.mutate(rng.choice(anchors), rng) if local else domain.sample(rng)
        if domain.split(task) != "train":
            continue
        if policy != "replay" and (task.key in seen or task.key in pool_keys):
            continue
        pool.append(task)
        pool_keys.add(task.key)
        guided += int(local)
    return pool, {"proposals": proposals, "guided_candidates": guided}


def select_indices(domain, tasks, probabilities, policy, rng, round_id, config):
    if policy == "uncertainty":
        order = sorted(range(len(tasks)), key=lambda i: (abs(probabilities[i] - 0.5), i))
        return order[:config["batch_size"]]
    if policy == "fixed_curriculum":
        progress = (round_id + 1) / config["rounds"]
        order = sorted(range(len(tasks)), key=lambda i: (abs(domain.difficulty(tasks[i]) - progress), i))
        return order[:config["batch_size"]]
    return rng.sample(range(len(tasks)), config["batch_size"])


def evaluation_tasks(domain, seed, config, stage):
    if stage == "development":
        return {"development": sample_partition(domain, Random(seed + 900000),
                                                 config["development_sizes"][domain.name], "development")}
    tasks = {"final": sample_partition(domain, Random(seed + 1000000), config["final_sizes"][domain.name], "final")}
    if domain.name == "boolean_programs":
        tasks["composition"] = sample_partition(domain, Random(seed + 1100000), config["composition_size"], "composition")
    return tasks


def check_ledgers(arms, config):
    labels = config["initial_examples"] + config["rounds"] * config["batch_size"]
    expected = {"label_calls": labels, "updates": labels * config["epochs"],
                "candidate_attempts": config["rounds"] * config["candidate_count"]}
    for policy in config["policies"]:
        ledger = arms[policy]["ledger"]
        if any(ledger[key] != value for key, value in expected.items()):
            raise RuntimeError(f"Unmatched budget: {policy}")
        if policy != "replay" and ledger["unique_labeled_tasks"] != labels:
            raise RuntimeError("Unexpected training duplicates")


def train_seed(domain, seed, config, stage):
    commitments = {split: fingerprint(tasks) for split, tasks in evaluation_tasks(domain, seed, config, stage).items()}
    initial = sample_partition(domain, Random(seed + 100000), config["initial_examples"], "train")
    warm = checked_training_feedback(domain, initial)
    start = make_student(domain, seed, config["hidden_units"])
    rate = config["learning_rates"][domain.name]
    start.fit(warm, config["epochs"], rate, Random(seed + 200000))
    initial_failures = [task for task, label in warm if start.predict(task) != label]
    frozen_state = deepcopy(start.state())
    initial_payload = [{"task": domain.encode(task), "key": task.key, "answer": label} for task, label in warm]
    arms = {"frozen": {"state": frozen_state, "training_keys": sorted(t.key for t in initial),
                        "ledger": {"label_calls": len(initial), "updates": start.updates,
                                   "candidate_attempts": 0, "unique_labeled_tasks": len(initial), "proposals": 0}}}
    practice, candidates, timings = [], [], {}
    for policy in config["policies"]:
        started = time.perf_counter()
        model = deepcopy(start)
        seen = {task.key for task in initial}
        failures, history = initial_failures[:], initial[:]
        rng, optimizer = Random(seed + 300000), Random(seed + 400000)
        ledger = {"label_calls": len(initial), "candidate_attempts": 0, "proposals": 0,
                  "practice_repeated_keys": 0, "guided_candidates": 0, "failed_attempts": 0}
        for round_id in range(config["rounds"]):
            tasks, pool_cost = candidate_pool(domain, rng, config["candidate_count"], policy,
                                              seen, failures, history, config)
            probabilities = [model.probability(task) for task in tasks]
            selected = select_indices(domain, tasks, probabilities, policy, rng, round_id, config)
            selected_tasks = [tasks[i] for i in selected]
            examples = checked_training_feedback(domain, selected_tasks)
            candidates.append({"domain": domain.name, "seed": seed, "policy": policy, "round": round_id + 1,
                               "candidate_keys": [t.key for t in tasks], "probabilities": probabilities,
                               "selected_indices": selected, **pool_cost})
            for index, (task, answer) in zip(selected, examples):
                prediction = int(probabilities[index] >= 0.5)
                failed = prediction != answer
                repeated = task.key in seen
                ledger["practice_repeated_keys"] += int(repeated)
                ledger["failed_attempts"] += int(failed)
                seen.add(task.key)
                history.append(task)
                if failed:
                    failures.append(task)
                practice.append({"domain": domain.name, "seed": seed, "policy": policy, "round": round_id + 1,
                                 "task": domain.encode(task), "key": task.key, "prediction": prediction,
                                 "probability": probabilities[index], "verified_answer": answer,
                                 "failed": failed, "repeated": repeated})
            failures = failures[-config["bank_size"]:]
            history = history[-config["bank_size"]:]
            model.fit(examples, config["epochs"], rate, optimizer)
            ledger["label_calls"] += len(examples)
            ledger["candidate_attempts"] += len(tasks)
            ledger["proposals"] += pool_cost["proposals"]
            ledger["guided_candidates"] += pool_cost["guided_candidates"]
        ledger.update(updates=model.updates, unique_labeled_tasks=len(seen))
        arms[policy] = {"state": model.state(), "training_keys": sorted(seen), "ledger": ledger}
        timings[policy] = round(time.perf_counter() - started, 6)
    if start.state() != frozen_state:
        raise RuntimeError("Frozen model changed")
    check_ledgers(arms, config)
    return {"domain": domain.name, "seed": seed, "evaluation_commitments_before_training": commitments,
            "initial_examples": initial_payload, "arms": arms}, practice, candidates, timings


def run_training(config, stage):
    validate_config(config)
    if stage not in ("development", "final"):
        raise ValueError("Invalid experiment stage")
    records, practice, candidates, timings = [], [], [], []
    for domain_name in config["domains"]:
        domain = get_domain(domain_name)
        for seed in config[stage + "_seeds"]:
            record, trace, pools, elapsed = train_seed(domain, seed, config, stage)
            records.append(record)
            practice.extend(trace)
            candidates.extend(pools)
            timings.append({"domain": domain_name, "seed": seed, "seconds_by_policy": elapsed})
    training = {"schema_version": 2, "stage": stage, "config": config, "config_sha256": digest(config),
                "split_version": SPLIT_VERSION, "protocol_sha256": protocol_hash(),
                "source_sha256": source_hashes(), "records": records}
    return training, practice, candidates, timings


def evaluate_training(training):
    config, stage = training["config"], training["stage"]
    validate_config(config)
    if training["source_sha256"] != source_hashes() or training["protocol_sha256"] != protocol_hash():
        raise RuntimeError("Source or registered protocol changed since training")
    if training["config_sha256"] != digest(config) or training["split_version"] != SPLIT_VERSION:
        raise RuntimeError("Configuration or split commitment changed")
    expected_records = {(name, seed) for name in config["domains"] for seed in config[stage + "_seeds"]}
    actual_records = [(row["domain"], row["seed"]) for row in training["records"]]
    if len(actual_records) != len(set(actual_records)) or set(actual_records) != expected_records:
        raise RuntimeError("Missing or duplicated experimental records")
    scores = []
    for row in training["records"]:
        domain = get_domain(row["domain"])
        check_ledgers(row["arms"], config)
        tests = evaluation_tasks(domain, row["seed"], config, stage)
        for split, tasks in tests.items():
            if fingerprint(tasks) != row["evaluation_commitments_before_training"][split]:
                raise RuntimeError("Evaluation questions changed")
            keys = {task.key for task in tasks}
            examples = [(task, domain.checked(task)) for task in tasks]
            arms = {}
            for policy, arm in row["arms"].items():
                if keys & set(arm["training_keys"]):
                    raise RuntimeError("Evaluation contamination detected")
                model = restore_student(domain, deepcopy(arm["state"]), config["hidden_units"])
                before = deepcopy(model.state())
                arms[policy] = {"metrics": evaluate(model, examples), "ledger": arm["ledger"]}
                if model.state() != before:
                    raise RuntimeError("Evaluation mutated the learner")
            scores.append({"domain": domain.name, "seed": row["seed"], "split": split,
                           "evaluation_fingerprint": fingerprint(tasks), "evaluation_label_calls": len(tasks),
                           "train_evaluation_overlap": 0, "arms": arms})
    return {"schema_version": 2, "stage": stage, "config_sha256": training["config_sha256"],
            "source_sha256": training["source_sha256"], "scores": scores,
            "summary": summarize(scores, config["bootstrap_resamples"])}


def bootstrap_interval(deltas, resamples):
    rng = Random(120213)
    means = sorted(statistics.mean(rng.choices(deltas, k=len(deltas))) for _ in range(resamples))
    return [means[int(0.025 * (resamples - 1))], means[int(0.975 * (resamples - 1))]]


def summarize(scores, resamples):
    groups = {}
    for row in scores:
        groups.setdefault(row["domain"] + "/" + row["split"], []).append(row)
    summaries = {}
    for key, rows in groups.items():
        policies = rows[0]["arms"]
        arms = {}
        for policy in policies:
            arms[policy] = {"mean_accuracy": statistics.mean(r["arms"][policy]["metrics"]["accuracy"] for r in rows),
                            "mean_log_loss": statistics.mean(r["arms"][policy]["metrics"]["log_loss"] for r in rows),
                            "mean_brier": statistics.mean(r["arms"][policy]["metrics"]["brier_score"] for r in rows),
                            "mean_unique_labels": statistics.mean(r["arms"][policy]["ledger"]["unique_labeled_tasks"] for r in rows)}
        deltas = [r["arms"]["failure_guided"]["metrics"]["accuracy"] - r["arms"]["uniform"]["metrics"]["accuracy"] for r in rows]
        regression = [r["arms"]["failure_guided"]["metrics"]["accuracy"] - r["arms"]["frozen"]["metrics"]["accuracy"] for r in rows]
        summaries[key] = {"seeds": len(rows), "arms": arms,
                          "primary_mean_paired_gain": statistics.mean(deltas),
                          "primary_seed_bootstrap_95_interval": bootstrap_interval(deltas, resamples),
                          "primary_positive_seeds": sum(delta > 0 for delta in deltas),
                          "failure_guided_minus_frozen": statistics.mean(regression)}
    return summaries


def render_report(result):
    lines = ["# Nachik milestone 2 — " + result["stage"] + " evaluation", "",
             "Two synthetic domains; no LLM, autonomous-research, novelty, or contest-performance claim.", "",
             "## Primary comparison: failure-guided minus uniform", "",
             "| Domain / split | Mean gain | Paired seed bootstrap 95% interval | Positive seeds |",
             "|---|---:|---:|---:|"]
    for key, group in result["summary"].items():
        lo, hi = group["primary_seed_bootstrap_95_interval"]
        lines.append(f"| {key} | {group['primary_mean_paired_gain']*100:+.2f} pp | [{lo*100:+.2f}, {hi*100:+.2f}] pp | {group['primary_positive_seeds']}/{group['seeds']} |")
    for key, group in result["summary"].items():
        lines.extend(["", "## " + key, "", "| Policy | Mean accuracy | Log loss | Brier | Mean unique training labels |",
                      "|---|---:|---:|---:|---:|"])
        for policy, metrics in group["arms"].items():
            lines.append(f"| {policy} | {metrics['mean_accuracy']:.2%} | {metrics['mean_log_loss']:.4f} | {metrics['mean_brier']:.4f} | {metrics['mean_unique_labels']:.1f} |")
        if key.endswith("/composition"):
            lines.append(f"\nFailure-guided minus frozen on composition: **{group['failure_guided_minus_frozen']*100:+.2f} pp**. A negative value is a regression and is retained.")
    lines.extend(["", "## Per-seed results", "", "| Domain / split | Seed | Policy | Accuracy | Label calls | Updates | Candidate attempts |",
                  "|---|---:|---|---:|---:|---:|---:|"])
    for row in result["scores"]:
        for policy, arm in row["arms"].items():
            ledger = arm["ledger"]
            lines.append(f"| {row['domain']}/{row['split']} | {row['seed']} | {policy} | {arm['metrics']['accuracy']:.2%} | {ledger['label_calls']} | {ledger['updates']} | {ledger['candidate_attempts']} |")
    lines.extend(["", "## Limits and interpretation", "",
                  "All trained arms match feedback queries, SGD updates, and candidate-attempt counts. Replay uses fewer unique examples; selected repeats are rechecked rather than passed off as new labels. Initial labels and their checks are shared across arms, while ledgers allocate that shared cost to each comparison arm.",
                  "Candidate proposal counts and elapsed times vary and are recorded in the training artifacts. Complete compute is not matched. Generator-side Boolean truth-table canonicalization is dataset preparation, not learner feedback; its work is outside the training-label ledger.",
                  "Boolean final and composition pools are tiny and shared across seeds. Seed bootstrap intervals are conditional on these public synthetic task families, not independent domains or real-world generalization. Primary comparisons were specified before final evaluation; other controls are exploratory without multiplicity-adjusted significance claims.",
                  "The composition stress test shifts both syntax and truth functions. Any drop cannot be causally attributed to syntax alone. A 53-input MLP is a limited baseline; poor transfer can reflect the representation or model as well as the curriculum.",
                  "Development and final partitions are namespaced separately from v0.1; their task family was already known. The final evaluator checks hashes, budgets, split commitments, and key overlap, but these are local integrity checks rather than protection from a malicious experimenter.",
                  "No superiority is presumed. Negative gains, regressions, all seeds, and all registered policies are included. This bounded milestone does not by itself pass the broader phase-2 generalization gate.", ""])
    return "\n".join(lines)


def write_json(path, payload):
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def write_training(out, training, practice, candidates, timings):
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / "training.json", training)
    for name, rows in (("practice.jsonl", practice), ("candidates.jsonl", candidates)):
        (out / name).write_text("".join(stable_json(row) + "\n" for row in rows), encoding="utf-8")
    manifest = {"source_sha256": training["source_sha256"], "config_sha256": training["config_sha256"],
                "files_sha256": {name: sha256((out / name).read_bytes()).hexdigest()
                                 for name in ("training.json", "practice.jsonl", "candidates.jsonl")}}
    write_json(out / "manifest.json", manifest)
    write_json(out / "runtime.json", {"python": sys.version.split()[0], "platform": platform.system(), "timings": timings})


def load_training(run):
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    for name in ("training.json", "practice.jsonl", "candidates.jsonl"):
        if sha256((run / name).read_bytes()).hexdigest() != manifest["files_sha256"][name]:
            raise RuntimeError("Training artifact hash mismatch: " + name)
    training = json.loads((run / "training.json").read_text(encoding="utf-8"))
    if training["config_sha256"] != manifest["config_sha256"] or training["source_sha256"] != manifest["source_sha256"]:
        raise RuntimeError("Manifest commitment mismatch")
    return training


def write_evaluation(out, result, training_manifest):
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / "results.json", result)
    (out / "report.md").write_text(render_report(result), encoding="utf-8")
    write_json(out / "manifest.json", {"training_manifest_sha256": sha256(training_manifest.read_bytes()).hexdigest(),
                                       "files_sha256": {name: sha256((out / name).read_bytes()).hexdigest()
                                                        for name in ("results.json", "report.md")}})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("develop", "train", "evaluate"))
    parser.add_argument("--config", type=Path, default=ROOT / "configs/milestone2-v02.json")
    parser.add_argument("--run", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output path exists; choose a fresh version")
    if args.command == "evaluate":
        if args.run is None:
            parser.error("--run is required for evaluation")
        result = evaluate_training(load_training(args.run))
        write_evaluation(args.out, result, args.run / "manifest.json")
        print(json.dumps(result["summary"], indent=2))
    else:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        stage = "development" if args.command == "develop" else "final"
        training, practice, candidates, timings = run_training(config, stage)
        write_training(args.out, training, practice, candidates, timings)
        if stage == "development":
            result = evaluate_training(training)
            write_evaluation(args.out / "evaluation", result, args.out / "manifest.json")
            print(json.dumps(result["summary"], indent=2))
        else:
            print(f"Saved {len(training['records'])} trained domain/seed records; final metrics not evaluated.")


if __name__ == "__main__":
    main()
