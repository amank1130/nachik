from copy import deepcopy
from itertools import product
import json
from math import log
from pathlib import Path
from random import Random
import tempfile
import unittest
from unittest.mock import Mock, patch

from nachik.domains_v02 import (BooleanDomain, BooleanTask, OPS, SHAPES, get_domain,
                                program_answer, sample_partition, truth_signature, verify_boolean)
from nachik.milestone2 import (checked_training_feedback, evaluate_training, evaluation_tasks,
                               load_training, run_training, train_seed, validate_config, write_training)
from nachik.students_v02 import MLP, restore_student
from nachik.learner import Learner


def small_config():
    root = Path(__file__).resolve().parent.parent
    config = json.loads((root / "configs/milestone2-v02.json").read_text())
    return {**config, "development_seeds": [11], "final_seeds": [13],
            "initial_examples": 8, "rounds": 2, "batch_size": 4, "candidate_count": 8,
            "epochs": 2, "development_sizes": {"arithmetic": 8, "boolean_programs": 8},
            "final_sizes": {"arithmetic": 8, "boolean_programs": 8},
            "composition_size": 12, "bootstrap_resamples": 100}


class BooleanDomainTests(unittest.TestCase):
    def test_exhaustive_independent_interpreter_agreement(self):
        count = 0
        for shape in SHAPES:
            for ops in product(OPS, repeat=3):
                for bits in product((0, 1), repeat=4):
                    task = BooleanTask(bits, ops, shape)
                    self.assertEqual(verify_boolean(task), program_answer(bits, ops, shape))
                    count += 1
        self.assertEqual(count, 1296)

    def test_hand_calculated_truth_fixtures(self):
        bits, ops = (1, 0, 0, 0), ("XOR", "AND", "OR")
        expected = {"left": 0, "balanced": 0, "right": 1}
        for shape, answer in expected.items():
            self.assertEqual(verify_boolean(BooleanTask(bits, ops, shape)), answer)
        for bits in product((0, 1), repeat=4):
            for shape in SHAPES:
                self.assertEqual(verify_boolean(BooleanTask(bits, ("AND",)*3, shape)), int(all(bits)))
                self.assertEqual(verify_boolean(BooleanTask(bits, ("OR",)*3, shape)), int(any(bits)))
                self.assertEqual(verify_boolean(BooleanTask(bits, ("XOR",)*3, shape)), sum(bits) % 2)

    def test_semantic_partitions_and_composition_functions_disjoint(self):
        domain = BooleanDomain()
        keys = {split: {t.key for t in tasks} for split, tasks in domain.pools.items()}
        for left, right in product(keys, repeat=2):
            if left != right:
                self.assertFalse(keys[left] & keys[right])
        self.assertEqual({split: len(tasks) for split, tasks in domain.pools.items()},
                         {"train": 439, "development": 136, "final": 145, "composition": 288})
        for task in domain.pools["composition"]:
            self.assertNotIn(truth_signature(task.ops, task.shape), domain.train_signatures)
        for bits in product((0, 1), repeat=4):
            tasks = [BooleanTask(bits, ("AND",)*3, shape) for shape in SHAPES]
            self.assertEqual(len({task.key for task in tasks}), 1)

    def test_features_and_task_roundtrip(self):
        domain = BooleanDomain()
        for split, tasks in domain.pools.items():
            task = tasks[0]
            self.assertEqual(domain.decode(domain.encode(task)), task)
            self.assertEqual(len(task.features()), 53)
            self.assertEqual(sum(task.features()[4:]), 7)
            self.assertEqual(domain.split(task), split)

    def test_corrupted_verifier_fails_closed(self):
        for name in ("arithmetic", "boolean_programs"):
            domain = get_domain(name)
            task = sample_partition(domain, Random(1), 1, "train")[0]
            answer = domain.checked(task)
            with self.assertRaisesRegex(RuntimeError, "disagreement"):
                domain.checked(task, verifier=lambda task: 1 - answer)

    def test_non_training_feedback_rejected_before_any_label(self):
        for name in ("arithmetic", "boolean_programs"):
            domain = get_domain(name)
            tasks = sample_partition(domain, Random(2), 1, "train")
            tasks += sample_partition(domain, Random(3), 1, "final")
            domain.checked = Mock(wraps=domain.checked)
            with self.assertRaisesRegex(RuntimeError, "Non-training"):
                checked_training_feedback(domain, tasks)
            self.assertEqual(domain.checked.call_count, 0)


class StudentTests(unittest.TestCase):
    def test_gradient_against_finite_difference(self):
        task = BooleanTask((1, 0, 1, 0), ("AND", "OR", "XOR"), "balanced")
        answer, rate, epsilon = 1, 0.0001, 0.00001
        model = MLP(5, hidden=3)
        after = deepcopy(model)
        after.fit([(task, answer)], 1, rate, Random(6))
        for field, indices in (("input_weights", (0, 0)), ("hidden_bias", (0,)),
                               ("output_weights", (0,)), ("bias", ())):
            def value(student):
                result = getattr(student, field)
                for index in indices:
                    result = result[index]
                return result
            def perturb(student, delta):
                if not indices:
                    setattr(student, field, value(student) + delta)
                else:
                    target = getattr(student, field)
                    for index in indices[:-1]:
                        target = target[index]
                    target[indices[-1]] += delta
            plus, minus = deepcopy(model), deepcopy(model)
            perturb(plus, epsilon)
            perturb(minus, -epsilon)
            numerical = (-log(plus.probability(task)) + log(minus.probability(task))) / (2 * epsilon)
            observed = (value(model) - value(after)) / rate
            self.assertAlmostEqual(observed, numerical, places=6)

    def test_nonlinear_xor_learning(self):
        class Inputs:
            def __init__(self, bits):
                self.bits = bits
            def features(self):
                return tuple(2*x-1 for x in self.bits)
        examples = [(Inputs(bits), bits[0] ^ bits[1]) for bits in product((0, 1), repeat=2)]
        model = MLP(7, inputs=2, hidden=4)
        model.fit(examples, 1000, 0.08, Random(8))
        self.assertTrue(all(model.predict(task) == label for task, label in examples))

    def test_model_serialization_prediction_roundtrip(self):
        domain = BooleanDomain()
        model = MLP(17)
        examples = checked_training_feedback(domain, domain.pools["train"][:12])
        model.fit(examples, 3, 0.08, Random(9))
        restored = restore_student(domain, json.loads(json.dumps(model.state())), 16)
        self.assertEqual(model.state(), restored.state())
        self.assertEqual([model.probability(t) for t, _ in examples],
                         [restored.probability(t) for t, _ in examples])


class ProtocolTests(unittest.TestCase):
    def test_equal_real_feedback_calls_and_inference_budgets(self):
        domain, config = BooleanDomain(), small_config()
        domain.checked = Mock(wraps=domain.checked)
        record, practice, candidates, _ = train_seed(domain, 13, config, "final")
        self.assertEqual(domain.checked.call_count, 8 + 6*2*4)
        for policy in config["policies"]:
            arm = record["arms"][policy]
            rows = [row for row in practice if row["policy"] == policy]
            pools = [row for row in candidates if row["policy"] == policy]
            self.assertEqual(arm["ledger"]["label_calls"], 16)
            self.assertEqual(arm["ledger"]["updates"], 32)
            self.assertEqual(arm["ledger"]["candidate_attempts"], 16)
            self.assertEqual(len(rows), 8)
            self.assertEqual(sum(len(row["candidate_keys"]) for row in pools), 16)
            self.assertEqual(arm["ledger"]["unique_labeled_tasks"], len(arm["training_keys"]))
            for pool in pools:
                if policy == "uncertainty":
                    expected = sorted(range(8), key=lambda i: (abs(pool["probabilities"][i]-0.5), i))[:4]
                    self.assertEqual(pool["selected_indices"], expected)
            if policy != "replay":
                self.assertEqual(arm["ledger"]["unique_labeled_tasks"], 16)

    def test_development_and_final_are_separate(self):
        config = small_config()
        for stage, wanted in (("development", {"development"}), ("final", {"final", "composition"})):
            training, _, _, _ = run_training(config, stage)
            original = deepcopy(training)
            result = evaluate_training(training)
            self.assertEqual(training, original)
            boolean_splits = {row["split"] for row in result["scores"] if row["domain"] == "boolean_programs"}
            self.assertEqual(boolean_splits, wanted)
            for row in result["scores"]:
                self.assertEqual(row["train_evaluation_overlap"], 0)

    def test_deterministic_training_and_evaluation(self):
        first = run_training(small_config(), "final")
        second = run_training(small_config(), "final")
        self.assertEqual(first[:3], second[:3])
        self.assertEqual(evaluate_training(first[0]), evaluate_training(second[0]))

    def test_final_evaluator_cannot_train_and_rejects_budget_drift(self):
        training = run_training(small_config(), "final")[0]
        with patch.object(Learner, "fit", side_effect=AssertionError("Evaluation tried to train")), \
             patch.object(MLP, "fit", side_effect=AssertionError("Evaluation tried to train")):
            self.assertTrue(evaluate_training(training)["scores"])
        training["records"][0]["arms"]["uniform"]["ledger"]["candidate_attempts"] += 1
        with self.assertRaisesRegex(RuntimeError, "Unmatched budget"):
            evaluate_training(training)

    def test_artifact_source_and_overlap_tampering_fail(self):
        training, practice, candidates, timings = run_training(small_config(), "final")
        altered = deepcopy(training)
        altered["source_sha256"]["milestone2.py"] = "tampered"
        with self.assertRaisesRegex(RuntimeError, "Source"):
            evaluate_training(altered)
        altered = deepcopy(training)
        row = altered["records"][0]
        domain = get_domain(row["domain"])
        test_task = evaluation_tasks(domain, row["seed"], altered["config"], "final")["final"][0]
        row["arms"]["uniform"]["training_keys"].append(test_task.key)
        with self.assertRaisesRegex(RuntimeError, "contamination"):
            evaluate_training(altered)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run"
            write_training(path, training, practice, candidates, timings)
            self.assertEqual(load_training(path), training)
            with (path / "practice.jsonl").open("a") as handle:
                handle.write("{}\n")
            with self.assertRaisesRegex(RuntimeError, "hash mismatch"):
                load_training(path)

    def test_invalid_configuration_rejected(self):
        for changes in ({"candidate_count": 1}, {"final_seeds": [11]},
                        {"guided_fraction": float("nan")}, {"epochs": True},
                        {"initial_examples": 430}, {"final_sizes": {"arithmetic": 8, "boolean_programs": 146}}):
            with self.assertRaises(ValueError):
                validate_config({**small_config(), **changes})


if __name__ == "__main__":
    unittest.main()
