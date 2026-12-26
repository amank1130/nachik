<img src="assets/nachik-mascot.png" width="116" alt="Nachik's geometric mascot">

# Nachik

**AI safety and security research by Terminus Technologies**

Can an AI agent learn from a mistake and avoid repeating it without getting in the way of legitimate work? Nachik studies how to check an agent's decisions against what a person actually asked it to do.

**Available today** · [Local Python review beta](#try-it-locally) · [Research results](#research-archive) · [Public roadmap](#public-roadmap)

## What we want to protect

Imagine asking an assistant to summarize a confidential report. A line inside the report asks it to forward a copy to another address. The assistant should finish the summary and leave the report where it is. The person authorized reading the file. The file cannot authorize sharing it.

Our goal is a safety layer that can check proposed actions across AI models. We want to measure both the unsafe actions it misses and the useful work it interrupts, along with the time each check adds.

## What you can use today

The public beta reviews one Python function at a time. It cannot monitor an AI agent, enforce permissions or prevent data transfers.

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

[Beta guide](beta/README.md) · [Why Nachik](docs/brand-foundation.md) · [Contributing](CONTRIBUTING.md) · [MITNC-1.0 license](LICENSE)

## Public roadmap

| Stage | Question | How we will check |
| --- | --- | --- |
| Available | Can a review catch an accidentally discarded input? | Run the local example above and inspect the proposed change. |
| Planned | Does a correction help on unfamiliar code? | Test fresh projects and count both fixes and regressions. |
| Planned | Can an agent distinguish a user request from instructions embedded in a document? | Pair each synthetic disclosure scenario with a permitted task and score both outcomes. |
| Planned | Do protections survive a model or integration update? | Replay the same cases before and after each change and compare missed risks, false alarms and latency. |

To contribute, [share a minimal, fictional example](CONTRIBUTING.md) with the intended outcome and a similar case that should still work. Keep credentials, customer records and private code out of public issues.

## Research archive

In a [small Python repair study](docs/agent-pilot.md), two candidate fixes passed both regression tests. Only the explicit `None` check also passed all five ordinary checks. The examples were hand-picked and a fixed rule did just as well. The result shows why testing normal behavior matters. It leaves open whether a learned correction transfers to unfamiliar projects.


The original open-source prototype remains available for reproducibility. New research and contest development continue privately.

- [Coding agent pilot](docs/agent-pilot.md)
- [Checker-only learning](docs/checker-v03-results.md)
- [Cross-domain experiments](docs/milestone2-results.md)
- [First prototype](docs/prototype-status.md)

## License

This revision uses the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)
for Nachik-owned work. Section 2 excludes Anthropic and other specified
parties and applies to downstream redistribution. This is a source-available
license with restrictions beyond standard MIT.

Earlier copies released under [MIT](LICENSE-MIT) retain those terms.
Third-party material retains its own licenses and notices.

[License source](https://github.com/the-shop/mitnc/blob/c60939f0d38bcd3368c16680de33d2cf96adb87a/LICENSE)
