"""Trusted local harness; symbolic task semantics stay outside the training API.

This process boundary is architectural, not an adversarial Python sandbox.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import statistics

from .checker_learning import Prompt, Student, train
from .domains_v02 import BooleanDomain, verify_boolean


ROOT = Path(__file__).resolve().parent.parent
CONFIG = {'protocol': 'nachik-checker-v03', 'seeds': [401, 409, 419, 421, 431,
          433, 439, 443, 449, 457], 'queries': 2048, 'hidden': 16,
          'learning_rate': 0.03, 'exploration': 0.3, 'bootstrap': 10000}


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return sha256(encode(value).encode()).hexdigest()


def sources():
    files = ['nachik/checker_learning.py', 'nachik/checker_experiment.py',
             'nachik/students_v02.py', 'nachik/domains_v02.py', 'nachik/domain.py',
             'nachik/learner.py', 'docs/checker-v03-protocol.md']
    return {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in files}


def pool(split):
    tasks = BooleanDomain().pools[split]
    # Both constituents belong to this split; no constituent crosses train/final.
    pairs = [(task, tasks[(i + 17) % len(tasks)]) for i, task in enumerate(tasks)]
    prompts = [Prompt(i, a.features() + b.features()) for i, (a, b) in enumerate(pairs)]
    return pairs, prompts


class LocalChecker:
    def __init__(self, pairs, mode, seed):
        if mode not in ('real', 'coin_flip'):
            raise ValueError('Unknown checker mode')
        self.pairs, self.mode, self.rng = pairs, mode, Random(seed)
        self.queries = 0

    def __call__(self, identifier, candidate):
        if type(identifier) is not int or not 0 <= identifier < len(self.pairs):
            raise ValueError('Only registered training identifiers are allowed')
        if type(candidate) is not int or candidate not in range(4):
            raise ValueError('Answer must be an integer in 0..3')
        self.queries += 1
        a, b = self.pairs[identifier]
        accepted = candidate == 2 * verify_boolean(a) + verify_boolean(b)
        return accepted if self.mode == 'real' else bool(self.rng.getrandbits(1))


def validate_config(config):
    if set(config) != set(CONFIG) or config['protocol'] != CONFIG['protocol']:
        raise ValueError('Unexpected protocol/configuration')
    if (any(type(config[k]) is not int or config[k] <= 0 for k in ('queries', 'hidden', 'bootstrap')) or
            not config['seeds'] or any(type(s) is not int for s in config['seeds']) or
            len(set(config['seeds'])) != len(config['seeds']) or
            not 0 < config['learning_rate'] <= 1 or not 0 <= config['exploration'] <= 1):
        raise ValueError('Invalid training configuration')


def run_training(config):
    validate_config(config)
    pairs, prompts = pool('train')
    records = []
    for seed in config['seeds']:
        rng = Random(seed + 10000)
        plan = [rng.choice(prompts) for _ in range(config['queries'])]
        arms = {}
        for mode in ('frozen', 'real', 'coin_flip'):
            student = Student(seed, hidden=config['hidden'])
            checker = LocalChecker(pairs, mode if mode != 'frozen' else 'real', seed + 20000)
            trace = [] if mode == 'frozen' else train(
                student, plan, checker, seed + 30000, config['learning_rate'], config['exploration'])
            arms[mode] = {'state': student.state(), 'queries': checker.queries,
                          'accepted': sum(row['accepted'] for row in trace), 'trace': trace}
        records.append({'seed': seed, 'arms': arms})
    return {'config': config, 'source_hashes': sources(), 'records': records}


def validate_training(data):
    if data['source_hashes'] != sources():
        raise ValueError('Source/protocol hashes changed')
    config = data['config']
    validate_config(config)
    if [r['seed'] for r in data['records']] != config['seeds']:
        raise ValueError('Seed mismatch')
    pairs, prompts = pool('train')
    for record in data['records']:
        seed = record['seed']
        if set(record['arms']) != {'frozen', 'real', 'coin_flip'}:
            raise ValueError('Missing control')
        rng = Random(seed + 10000)
        plan = [rng.randrange(len(prompts)) for _ in range(config['queries'])]
        for mode, arm in record['arms'].items():
            trace = arm['trace']
            expected = 0 if mode == 'frozen' else config['queries']
            if arm['queries'] != expected or len(trace) != expected:
                raise ValueError('Query budget mismatch')
            checker = LocalChecker(pairs, 'real' if mode == 'frozen' else mode, seed + 20000)
            for identifier, row in zip(plan, trace):
                if row['identifier'] != identifier or type(row['accepted']) is not bool:
                    raise ValueError('Practice plan/feedback mismatch')
                if checker(identifier, row['candidate']) != row['accepted']:
                    raise ValueError('Feedback audit failed')
            if sum(row['accepted'] for row in trace) != arm['accepted']:
                raise ValueError('Acceptance ledger mismatch')
            if any(m['updates'] != arm['accepted'] for m in arm['state']):
                raise ValueError('Update ledger mismatch')
            if mode == 'frozen' and arm['state'] != Student(seed, hidden=config['hidden']).state():
                raise ValueError('Frozen model changed')


def evaluate(data):
    validate_training(data)
    rows = []
    for record in data['records']:
        row = {'seed': record['seed'], 'splits': {}}
        for split in ('final', 'composition'):
            pairs, prompts = pool(split)
            labels = [2 * verify_boolean(a) + verify_boolean(b) for a, b in pairs]
            scores = {}
            for arm, saved in record['arms'].items():
                model = Student.restore(saved['state'], hidden=data['config']['hidden'])
                correct = sum(model.predict(p) == y for p, y in zip(prompts, labels))
                scores[arm] = correct / len(labels)
            scores['contest_style_gain'] = scores['real'] - max(scores['frozen'], scores['coin_flip'])
            row['splits'][split] = scores
        rows.append(row)
    summary = {}
    for split in ('final', 'composition'):
        values = [row['splits'][split] for row in rows]
        delta = [v['contest_style_gain'] for v in values]
        rng = Random(991)
        boot = sorted(statistics.mean(rng.choices(delta, k=len(delta)))
                      for _ in range(data['config']['bootstrap']))
        summary[split] = {key: statistics.mean(v[key] for v in values) for key in values[0]}
        summary[split]['gain_ci95'] = [boot[int(len(boot)*0.025)], boot[int(len(boot)*0.975)]]
        summary[split]['positive_seeds'] = sum(d > 0 for d in delta)
    return {'training_digest': digest(data), 'rows': rows, 'summary': summary}


def write_training(out, config):
    out.mkdir(parents=True, exist_ok=False)
    data = run_training(config)
    (out / 'training.json').write_text(encode(data) + '\n', encoding='utf-8')
    (out / 'manifest.json').write_text(encode({'training_digest': digest(data),
         'config': config, 'source_hashes': data['source_hashes']}) + '\n', encoding='utf-8')


def load_training(run):
    data = json.loads((run / 'training.json').read_text(encoding='utf-8'))
    manifest = json.loads((run / 'manifest.json').read_text(encoding='utf-8'))
    if manifest != {'training_digest': digest(data), 'config': data['config'],
                    'source_hashes': data['source_hashes']}:
        raise ValueError('Training manifest mismatch')
    return data


def write_evaluation(run, out):
    data = load_training(run)
    result = evaluate(data)
    out.mkdir(parents=True, exist_ok=False)
    (out / 'results.json').write_text(encode(result) + '\n', encoding='utf-8')
    lines = ['# Checker-only v03: local synthetic results', '',
             'Four-answer paired Boolean tasks; these are not official contest scores.', '',
             '| Split | Frozen | Real checker | Coin flip | Adjusted gain | 95% paired-seed CI |',
             '|---|---:|---:|---:|---:|---:|']
    for split, s in result['summary'].items():
        lo, hi = s['gain_ci95']
        lines.append(f"| {split} | {s['frozen']:.2%} | {s['real']:.2%} | {s['coin_flip']:.2%} | "
                     f"{100*s['contest_style_gain']:+.2f} pp | [{100*lo:+.2f}, {100*hi:+.2f}] pp |")
    lines += ['', 'Adjusted gain is real minus max(frozen, coin flip), computed per seed.',
              'CI resamples seeds on this fixed public task pool; it is not a task-population CI.',
              'Real/coin arms match query budgets and task schedules; accepted-update counts differ.',
              'The coin-flip arm is not required to score zero on this synthetic domain.']
    (out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return result['summary']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('train')
    p.add_argument('--out', type=Path, required=True)
    p = sub.add_parser('evaluate')
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'train':
        write_training(args.out, CONFIG)
    else:
        print(json.dumps(write_evaluation(args.run, args.out), indent=2))


if __name__ == '__main__':
    main()
