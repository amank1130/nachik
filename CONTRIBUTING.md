# Contributing to Nachik

Nachik welcomes reproducible experiments, stronger independent checkers, useful negative results, and carefully scoped improvements.

## Development

Use Python 3.11 or newer. No third-party packages are needed for prototype 0.1.

```sh
python -m unittest discover -s tests -v
python -m nachik --config configs/prototype-v01.json --out runs/my-experiment
```

Choose a fresh output directory. Recorded runs are evidence; do not overwrite them. `runs/prototype-v01` is the original run, and `runs/reproduction-01` is its recorded reproduction.

For a change to the learning method, state the hypothesis, fix the configuration before evaluating it, and retain all seeds and outcomes. Keep development feedback separate from final evaluation. Report labels, attempts, updates, compute, and any checker disagreements. Never describe this small classifier as a language model or autonomous researcher.

Before proposing a pull request, run the integrity tests, describe what changed and how it was checked, and explain any effect on previous results. Contributions are licensed under the repository's [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE).

## Privacy

Do not commit API keys, credentials, personal records, private datasets, local absolute paths, or unrelated project material. Configure a GitHub noreply commit email if you want to keep your personal email private. Put only public research information in issues and pull requests.
