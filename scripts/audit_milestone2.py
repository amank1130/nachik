"""Post-experiment audit: replay no training; recheck traces and reproduction hashes."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from nachik.domains_v02 import get_domain
from nachik.milestone2 import check_ledgers, load_training, source_hashes


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def read_lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def audit(training_path, evaluation_path, repeat_training, repeat_evaluation):
    training = load_training(training_path)
    require(training["source_sha256"] == source_hashes(), "Experimental source changed")
    config = training["config"]
    domains = {name: get_domain(name) for name in config["domains"]}
    traces = defaultdict(list)
    for row in read_lines(training_path / "practice.jsonl"):
        traces[(row["domain"], row["seed"], row["policy"], row["round"])].append(row)
    candidate_rows = read_lines(training_path / "candidates.jsonl")
    audited_practice = 0
    for pool in candidate_rows:
        key = (pool["domain"], pool["seed"], pool["policy"], pool["round"])
        selected = pool["selected_indices"]
        require(len(pool["candidate_keys"]) == config["candidate_count"], "Candidate count differs")
        require(len(selected) == len(set(selected)) == config["batch_size"], "Selection budget differs")
        rows = traces.pop(key)
        require(len(rows) == len(selected), "Selected trace count differs")
        domain = domains[pool["domain"]]
        for index, row in zip(selected, rows):
            task = domain.decode(row["task"])
            require(domain.split(task) == "train", "Non-training trace")
            require(task.key == row["key"] == pool["candidate_keys"][index], "Selected key differs")
            require(row["probability"] == pool["probabilities"][index], "Selected probability differs")
            require(domain.checked(task) == row["verified_answer"], "Stored feedback differs")
            require(row["prediction"] == int(row["probability"] >= 0.5), "Prediction differs")
            require(row["failed"] == (row["prediction"] != row["verified_answer"]), "Error flag differs")
            audited_practice += 1
    require(not traces, "Orphaned selected-task traces")
    require(len(candidate_rows) == len(training["records"]) * len(config["policies"]) * config["rounds"],
            "Candidate decision records missing")
    all_practice = read_lines(training_path / "practice.jsonl")
    audited_initial = 0
    for record in training["records"]:
        check_ledgers(record["arms"], config)
        domain = domains[record["domain"]]
        initial = set()
        for example in record["initial_examples"]:
            task = domain.decode(example["task"])
            require(domain.split(task) == "train", "Initial task outside training")
            require(task.key == example["key"] and domain.checked(task) == example["answer"], "Initial feedback differs")
            initial.add(task.key)
            audited_initial += 1
        for policy in config["policies"]:
            seen = set(initial)
            rows = [row for row in all_practice if (row["domain"], row["seed"], row["policy"]) ==
                    (record["domain"], record["seed"], policy)]
            require(len(rows) == config["rounds"] * config["batch_size"], "Practice budget differs")
            for row in rows:
                require(row["repeated"] == (row["key"] in seen), "Repeat flag differs")
                seen.add(row["key"])
            arm = record["arms"][policy]
            require(seen == set(arm["training_keys"]), "Checkpoint training keys differ")
            require(len(seen) == arm["ledger"]["unique_labeled_tasks"], "Unique-label ledger differs")
            require(arm["state"]["updates"] == arm["ledger"]["updates"], "Checkpoint update ledger differs")
    manifest = json.loads((evaluation_path / "manifest.json").read_text(encoding="utf-8"))
    require(manifest["training_manifest_sha256"] == file_hash(training_path / "manifest.json"), "Evaluation run binding differs")
    for name, expected in manifest["files_sha256"].items():
        require(file_hash(evaluation_path / name) == expected, "Evaluation artifact changed")
    comparisons = {}
    for original, repeat, names in ((training_path, repeat_training, ("training.json", "practice.jsonl", "candidates.jsonl")),
                                     (evaluation_path, repeat_evaluation, ("results.json", "report.md"))):
        for name in names:
            value = file_hash(original / name)
            require(value == file_hash(repeat / name), "Reproduction differs: " + name)
            comparisons[name] = value
    return {"registered_source_commit": "c5f6e8a80163b3b8647f81f432d64e43a4b2dbbb",
            "domain_seed_records": len(training["records"]),
            "trained_policy_runs": len(training["records"]) * len(config["policies"]),
            "audited_selected_practice_labels": audited_practice,
            "audited_shared_initial_labels": audited_initial,
            "candidate_decision_records": len(candidate_rows),
            "label_calls_per_trained_arm": config["initial_examples"] + config["rounds"] * config["batch_size"],
            "candidate_attempts_per_trained_arm": config["rounds"] * config["candidate_count"],
            "updates_per_trained_arm": (config["initial_examples"] + config["rounds"] * config["batch_size"]) * config["epochs"],
            "reproduced_sha256": comparisons,
            "note": "Post-experiment feedback rechecks are an audit, not training-budget calls. Timings excluded from exact reproduction."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a fresh audit output file")
    runs = ROOT / "runs"
    evidence = audit(runs / "milestone2-v02-final-training", runs / "milestone2-v02-final-evaluation",
                     runs / "milestone2-v02-reproduction-training", runs / "milestone2-v02-reproduction-evaluation")
    args.out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in evidence.items() if key != "reproduced_sha256"}, indent=2))


if __name__ == "__main__":
    main()
