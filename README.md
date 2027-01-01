# ModelBench

Compare latency and generation throughput for local Ollama models using a shared prompt set. Results include raw responses for manual quality review.

## Run

Install Python 3.10+ and run Ollama with your chosen models already installed.

```bash
python modelbench.py --models llama3.2 qwen2.5 --repeat 2
```

Edit `prompts.txt` or pass `--prompts my-prompts.txt`. Each nonempty line is one prompt. Results are written to `results.json`; use `--output` to change the path.

## Test

```bash
python -m unittest discover -v
```

The first run may include model loading time. Hardware, model settings and prompt length affect results. Throughput uses Ollama's reported evaluation duration. Quality is not automatically scored.
