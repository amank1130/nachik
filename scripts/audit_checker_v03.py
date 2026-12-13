"""Verify the registered checker-only run against a fresh-process reproduction."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from nachik.checker_experiment import CONFIG, load_training, validate_training


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    original = load_training(ROOT / 'runs/checker-v03-training')
    replay = load_training(ROOT / 'runs/checker-v03-reproduction-training')
    if original['config'] != CONFIG or replay['config'] != CONFIG:
        raise ValueError('Run does not match registered configuration')
    for data in (original, replay):
        validate_training(data)
    hashes = {}
    for suffix, names in (('training', ('training.json', 'manifest.json')),
                          ('evaluation', ('results.json', 'report.md'))):
        for name in names:
            path = ROOT / f'runs/checker-v03-{suffix}' / name
            other = ROOT / f'runs/checker-v03-reproduction-{suffix}' / name
            if path.read_bytes() != other.read_bytes():
                raise ValueError(f'Reproduction differs: {name}')
            hashes[f'{suffix}/{name}'] = sha256(path.read_bytes()).hexdigest()
    result = {'status': 'passed', 'protocol_commit': 'b5405d578d4ae0f444f5dcab49a45725174330c7',
              'python': platform.python_version(), 'platform': platform.system(),
              'seeds': len(CONFIG['seeds']), 'queries_per_trained_arm': CONFIG['queries'],
              'feedback_rows_audited_per_run': len(CONFIG['seeds']) * CONFIG['queries'] * 2,
              'exact_reproduction_sha256': hashes}
    args.out.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
