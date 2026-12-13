import unittest
from scripts.repair_pilot import run
from nachik.repair import learn, suggest
from contest.student import Student


class PilotTests(unittest.TestCase):
    def test_transfer_and_preservation(self):
        report = run()
        for case in report["cases"].values():
            self.assertNotEqual(case["unchanged"]["0"], "pass")
            self.assertEqual(set(case[report["learned"]].values()), {"pass"})
            self.assertTrue(case["patch"])

    def test_no_learning_without_failure(self):
        self.assertEqual(learn("pass", lambda _: True), "unchanged")
        with self.assertRaises(ValueError):
            learn("pass", lambda _: False)

    def test_preserve_nonoptional(self):
        src = "def f(a, b=0): return a or b"
        self.assertEqual(suggest(src, "present"), src)

    def test_step_limit_and_inference(self):
        model = Student(7, "cpu")
        calls = []
        model.step(lambda p, a: calls.append(p) or "yes")
        self.assertEqual(len(calls), 10000)
        before = repr(model.counts)
        self.assertEqual(len(model.answer(["unknown", "1"])), 2)
        self.assertEqual(before, repr(model.counts))

    def test_broken_and_no_never_reinforce(self):
        for answer in ("broken", "no"):
            model = Student(1, "cpu")
            model.step(lambda *_: answer)
            self.assertFalse(model.counts)
