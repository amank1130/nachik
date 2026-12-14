# Nachik

**A local Python code review beta by Terminus Technologies**

AI coding agents can repeat a small mistake across many files. Nachik explores how to catch those mistakes without breaking code that already behaves as intended.

The beta checks one common Python pattern. When an optional argument defaults to `None`, a truthiness check can silently discard a value the caller supplied.

## Try it locally

With Python 3.11 or newer, run this from the repository root.

```sh
python beta/server.py
```

Open [Nachik in your browser](http://127.0.0.1:8765) and select **Review function**. You can also paste one standalone Python function. The beta parses your code locally without executing it. It shows a diff for you to review and leaves your files untouched.

## What to look for

```python
def collect(items, output=None):
    output = output or []
    output.extend(items)
    return output
```

If the caller passes an empty list, the function creates a different list. If the caller expects the original list to be updated, use `if output is None:` before creating a new one.

Some functions intentionally treat empty values as missing. Check the intended behavior before accepting a suggestion. The beta uses a fixed rule and does not learn from your snippets.

[Beta guide](beta/README.md) · [Why Nachik](docs/brand-foundation.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)

## Research archive

The original open-source prototype remains available for reproducibility. New research and contest development continue privately.

- [Coding agent pilot](docs/agent-pilot.md)
- [Checker-only learning](docs/checker-v03-results.md)
- [Cross-domain experiments](docs/milestone2-results.md)
- [First prototype](docs/prototype-status.md)
