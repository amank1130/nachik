from copy import deepcopy
from pathlib import Path
from random import Random
import tempfile
import unittest
from unittest.mock import patch

from nachik.checker_learning import Prompt, Student, train
from nachik.checker_experiment import (CONFIG, LocalChecker, digest, evaluate,
    load_training, pool, run_training, validate_training, write_training)
from nachik.domains_v02 import program_answer, verify_boolean


def small_config():
    return {**CONFIG, 'seeds': [31, 37], 'queries': 12, 'bootstrap': 100}


class CheckerLearningTests(unittest.TestCase):
    def test_acceptance_uses_only_own_candidate_not_correct_labels(self):
        prompt = Prompt(0, (0.0,) * 106)
        model = Student(3)
        with patch.object(model, 'propose', return_value=2), patch.object(model, 'accept') as accept:
            trace = train(model, [prompt, prompt], lambda *_: True, 9)
            self.assertEqual(accept.call_count, 2)
            self.assertEqual(accept.call_args.args[:2], (prompt, 2))
            self.assertEqual([t['candidate'] for t in trace], [2, 2])

    def test_rejection_never_updates_or_inverts_answer(self):
        model = Student(3)
        before = deepcopy(model.state())
        trace = train(model, [Prompt(0, (0.0,) * 106)] * 10, lambda *_: False, 1)
        self.assertEqual(before, model.state())
        self.assertTrue(all(not t['accepted'] for t in trace))

    def test_non_boolean_feedback_fails_closed(self):
        for feedback in (0, 1, 'yes', {'answer': 2}, None):
            model = Student(1)
            before = deepcopy(model.state())
            with self.assertRaises(TypeError):
                train(model, [Prompt(0, (0.0,) * 106)], lambda *_: feedback, 1)
            self.assertEqual(before, model.state())

    def test_checker_accepts_exactly_one_of_four_candidates(self):
        pairs, _ = pool('train')
        checker = LocalChecker(pairs, 'real', 7)
        for i, (a, b) in enumerate(pairs):
            expected = 2 * program_answer(a.bits, a.ops, a.shape) + program_answer(b.bits, b.ops, b.shape)
            self.assertEqual([checker(i, c) for c in range(4)], [c == expected for c in range(4)])

    def test_invalid_requests_do_not_consume_budget(self):
        pairs, _ = pool('train')
        checker = LocalChecker(pairs, 'real', 1)
        for identifier, candidate in ((-1, 0), (len(pairs), 0), (True, 0), (0, 4), (0, True)):
            with self.assertRaises(ValueError):
                checker(identifier, candidate)
        self.assertEqual(checker.queries, 0)

    def test_coin_stream_independent_of_task_answer_and_candidates(self):
        pairs, _ = pool('train')
        a = LocalChecker(pairs, 'coin_flip', 113)
        b = LocalChecker(pairs, 'coin_flip', 113)
        expected = Random(113)
        for i in range(100):
            flip = bool(expected.getrandbits(1))
            self.assertEqual(a(i % len(pairs), 0), flip)
            self.assertEqual(b((i+20) % len(pairs), 3), flip)

    def test_partition_constituents_disjoint_and_features_unlabelled(self):
        keys = {}
        for split in ('train', 'final', 'composition'):
            pairs, prompts = pool(split)
            keys[split] = {t.key for pair in pairs for t in pair}
            self.assertEqual(len(prompts), len(pairs))
            self.assertEqual(set(vars(prompts[0])), {'identifier', 'vector'})
            self.assertEqual(len(prompts[0].vector), 106)
        for a, b in (('train', 'final'), ('train', 'composition'), ('final', 'composition')):
            self.assertFalse(keys[a] & keys[b])

    def test_deterministic_replay_budgets_and_update_counts(self):
        data = run_training(small_config())
        self.assertEqual(data, run_training(small_config()))
        validate_training(data)
        for record in data['records']:
            arms = record['arms']
            self.assertEqual(arms['real']['queries'], 12)
            self.assertEqual(arms['coin_flip']['queries'], 12)
            self.assertEqual([t['identifier'] for t in arms['real']['trace']],
                             [t['identifier'] for t in arms['coin_flip']['trace']])
            for arm in arms.values():
                self.assertTrue(all(m['updates'] == arm['accepted'] for m in arm['state']))

    def test_evaluation_does_not_train_or_modify_state(self):
        data = run_training(small_config())
        before = digest(data)
        with patch.object(Student, 'accept', side_effect=AssertionError('evaluation trained')):
            result = evaluate(data)
        self.assertEqual(before, digest(data))
        for row in result['rows']:
            for scores in row['splits'].values():
                self.assertAlmostEqual(scores['contest_style_gain'],
                    scores['real'] - max(scores['frozen'], scores['coin_flip']))

    def test_feedback_source_budget_and_frozen_tampering_rejected(self):
        original = run_training(small_config())
        for kind in ('feedback', 'source', 'budget', 'frozen'):
            data = deepcopy(original)
            arm = data['records'][0]['arms']['real']
            if kind == 'feedback':
                arm['trace'][0]['accepted'] = not arm['trace'][0]['accepted']
            elif kind == 'source':
                data['source_hashes']['nachik/checker_learning.py'] = 'wrong'
            elif kind == 'budget':
                arm['queries'] += 1
            else:
                data['records'][0]['arms']['frozen']['state'][0]['bias'] += 1
            with self.assertRaises(ValueError):
                evaluate(data)

    def test_manifest_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'run'
            write_training(out, small_config())
            data = load_training(out)
            self.assertEqual(data['config'], small_config())
            p = out / 'training.json'
            p.write_text(p.read_text().replace('"queries":12', '"queries":13'), encoding='utf-8')
            with self.assertRaises(ValueError):
                load_training(out)

    def test_student_roundtrip(self):
        model = Student(3)
        prompt = Prompt(1, tuple([1.0] * 106))
        model.accept(prompt, 2, 0.03, Random(1))
        restored = Student.restore(model.state())
        self.assertEqual(model.state(), restored.state())
        self.assertEqual(model.probabilities(prompt), restored.probabilities(prompt))

    def test_invalid_training_config(self):
        for key, value in (('queries', 0), ('hidden', -1), ('bootstrap', 0),
                           ('seeds', [1, 1]), ('learning_rate', float('nan')),
                           ('exploration', -0.1)):
            with self.assertRaises(ValueError):
                run_training({**small_config(), key: value})


if __name__ == '__main__':
    unittest.main()
