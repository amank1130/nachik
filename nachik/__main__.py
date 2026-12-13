import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
import time

from .experiment import DEFAULT_CONFIG, markdown_report, run_experiment


def main():
    parser = argparse.ArgumentParser(description="Run Nachik's offline research prototype")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--out", type=Path, default=Path("runs/prototype-v01"))
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output path exists; choose a fresh path to preserve prior runs")
    config = json.loads(args.config.read_text(encoding="utf-8")) if args.config else dict(DEFAULT_CONFIG)
    started = time.perf_counter()
    result, traces = run_experiment(config)
    source_hashes = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob("*.py"))}
    result["source_sha256"] = source_hashes
    args.out.mkdir(parents=True)
    (args.out / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (args.out / "practice.jsonl").write_text("".join(json.dumps(t, sort_keys=True) + "\n" for t in traces), encoding="utf-8")
    (args.out / "report.md").write_text(markdown_report(result), encoding="utf-8")
    manifest = {"python": sys.version.split()[0], "platform": platform.system(),
                "elapsed_seconds": round(time.perf_counter() - started, 3),
                "artifacts_sha256": {name: sha256((args.out / name).read_bytes()).hexdigest()
                                     for name in ("results.json", "practice.jsonl", "report.md")}}
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.out), "summary": result["summary"],
                      "mean_paired_gain_over_uniform": result["mean_paired_gain_over_uniform"]}, indent=2))


if __name__ == "__main__":
    main()
