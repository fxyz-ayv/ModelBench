"""Benchmark local Ollama models against the same set of prompts."""
import argparse
import json
from pathlib import Path
import statistics
import time
from urllib.request import Request, urlopen


def run_model(model, prompt):
    body = json.dumps({"model": model, "prompt": prompt, "stream": False,
                       "options": {"temperature": 0}}).encode()
    req = Request("http://localhost:11434/api/generate", data=body,
                  headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    with urlopen(req, timeout=600) as response:
        data = json.load(response)
    elapsed = time.perf_counter() - start
    duration = data.get("eval_duration", 0) / 1e9
    return {"model": model, "seconds": round(elapsed, 4),
            "tokens": data.get("eval_count", 0),
            "tokens_per_second": round(data.get("eval_count", 0)/duration, 2) if duration else None,
            "response": data.get("response", "")}


def summarize(rows):
    values = [r["seconds"] for r in rows if "seconds" in r]
    return {"successful_runs": len(values), "median_seconds": round(statistics.median(values), 4) if values else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--prompts", type=Path, default=Path(__file__).with_name("prompts.txt"))
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--output", type=Path, default=Path("results.json"))
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    prompts = [p.strip() for p in args.prompts.read_text(encoding="utf-8").splitlines() if p.strip()]
    if not prompts:
        parser.error("Prompt file is empty")
    rows = []
    for model in args.models:
        for _ in range(args.repeat):
            for prompt in prompts:
                try:
                    rows.append({**run_model(model, prompt), "prompt": prompt})
                except (OSError, ValueError, KeyError) as exc:
                    rows.append({"model": model, "prompt": prompt, "error": str(exc)})
                    print(f"{model}: {exc}")
                    break
    summary = {m: summarize([r for r in rows if r["model"] == m]) for m in args.models}
    args.output.write_text(json.dumps({"summary": summary, "runs": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
