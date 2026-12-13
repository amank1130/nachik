from copy import deepcopy
from random import Random
import unittest

from nachik.domain import Task, checked_answer, generator_answer, propose, uniform_tasks, verify
from nachik.experiment import DEFAULT_CONFIG, run_experiment
from nachik.learner import Learner, evaluate


class DomainTests(unittest.TestCase):
    def test_independent_verifier_all_operands_and_boundary_cases(self):
        for a in range(100):
            for b in range(100):
                for threshold in {0, 198, max(0, a+b-1), a+b, min(198, a+b+1)}:
                    task = Task(a, b, threshold)
                    self.assertEqual(verify(task), generator_answer(task), task.key)

    def test_random_interior_cases(self):
        rng = Random(90210)
        for _ in range(10000):
            task = propose(rng)
            self.assertEqual(verify(task), generator_answer(task))

    def test_swapped_operands_cannot_leak_across_splits(self):
        rng = Random(31)
        for _ in range(2000):
            task = propose(rng)
            other = Task(task.b, task.a, task.threshold)
            self.assertEqual(task.key, other.key)
            self.assertEqual(task.split, other.split)

    def test_invalid_task(self):
        for values in ((-1, 0, 0), (0, 100, 0), (0, 0, 199), (True, 1, 2)):
            with self.assertRaises(ValueError):
                Task(*values)

    def test_learning_changes_weights_and_improves_on_training_domain(self):
        tasks = uniform_tasks(Random(5), 256, "train")
        examples = [(t, checked_answer(t)) for t in tasks]
        model = Learner(5)
        before = evaluate(model, examples)["accuracy"]
        original = deepcopy(model.state())
        model.fit(examples, 12, 0.15, Random(6))
        self.assertNotEqual(model.state()["weights"], original["weights"])
        self.assertGreater(evaluate(model, examples)["accuracy"], before + 0.1)


class ExperimentTests(unittest.TestCase):
    def config(self):
        return {**DEFAULT_CONFIG, "seeds": [13], "initial_examples": 32,
                "rounds": 2, "batch_size": 16, "test_size": 64, "epochs": 3}

    def test_repeatable_and_equal_budget_without_leakage(self):
        result, traces = run_experiment(self.config())
        repeated, repeated_traces = run_experiment(self.config())
        self.assertEqual(result, repeated)
        self.assertEqual(traces, repeated_traces)
        seed = result["seeds"][0]
        self.assertEqual(seed["train_test_overlap"], 0)
        self.assertEqual(seed["verifier_disagreements"], 0)
        uniform, guided = (seed["arms"][a] for a in ("uniform", "failure_guided"))
        self.assertEqual(uniform["labels"], guided["labels"])
        self.assertEqual(uniform["updates"], guided["updates"])
        self.assertEqual(uniform["labels"], 64)
        self.assertEqual(seed["arms"]["frozen"]["labels"], 32)
        for trace in traces:
            self.assertEqual(Task(**trace["task"]).split, "train")
        for policy in ("uniform", "failure_guided"):
            keys = [t["task_key"] for t in traces if t["policy"] == policy]
            self.assertEqual(len(keys), len(set(keys)))

    def test_invalid_budget_fails(self):
        with self.assertRaises(ValueError):
            run_experiment({**self.config(), "batch_size": 0})


if __name__ == "__main__":
    unittest.main()
