# FreeAss — a Bash-only terminal coding agent

<img src="brand/freeass.svg" width="104" alt="FreeAss: mocha terminal icon">

**One terminal. One Bash tool. That's it.**

Microsoft gave the model a free hand. We went the other way.

FreeAss is a small Python CLI for an LLM to inspect and edit a disposable working copy. It talks to an OpenAI-compatible API and offers one tool: `bash(command)`. No MCP, browser, subagents, managed memory, or third-party Python packages. Bash runs in Docker, not directly on the host.

[Русский README](README.ru.md) · [Benchmark methods and raw data](bench/README.md) · [Security notes](SECURITY.md)

## Quick start

Use Python 3.10+, Docker (Linux, macOS, or Windows via WSL2), and a Chat Completions endpoint with tool calling. Run from the repository directory.

```bash
docker pull bash:5.2
mkdir -p ./try-freeass
printf 'hello\n' > ./try-freeass/input.txt
python3 freeass.py --model YOUR_MODEL --work ./try-freeass \
  'Use Bash to copy input.txt to copy.txt, then check they match.'
```

The default endpoint is `http://127.0.0.1:8000/v1`. Set `FREEASS_API_KEY` privately if your endpoint requires one. For DeepSeek Flash, pass `--api https://api.deepseek.com --model deepseek-flash --no-thinking`. Add `--metrics ./run-metrics.json` to capture API usage and wall time without prompts, responses, or keys.

Review each command before approving. The container has no network and only mounts the working copy; tool output can still be sent to your model provider. Use a disposable copy with no secrets. For Python projects, use a pre-pulled image such as `python:3.12-slim` with `--image`.

## DeepSeek Flash coding pilot

![FreeAss pilot: 4 of 4 local tasks; estimated peak API cost $0.000291, 4.44 seconds and 557 tokens per task](brand/freeass-four-metrics.jpg)

Four local Python tasks, one Bash patch proposal per task, then manual review and independent grading. **4/4 passed, 19/19 checks; 557 tokens and 4.44s of API time per task on average.** The chart’s $0.000291/task is an upper estimate using [DeepSeek’s peak, cache-miss rates](https://api-docs.deepseek.com/quick_start/pricing/), not observed billing. This is a one-shot pilot, not a full agent run. [Raw results](bench/pilot-results.json) · [Separate live Bash smoke test](brand/freeass-smoke-hero.jpg).

### Published Freehand reference

![FreeAss pilot next to Freehand published reference; different tasks and scoring](brand/freeass-freehand-context.jpg)

[Microsoft reports](https://github.com/microsoft/FreeHand#benchmarks) **23.8% with Freehand** on Terminal-Bench 4 using DeepSeek V4.1 Flash. Its numbers come from a different task set, scoring protocol and runner. Our four tasks are not Terminal-Bench tasks. We did not rerun Freehand, and these results do not establish which harness is better.

## Tests

```bash
python3 -m unittest -v
python3 -m unittest discover -s bench -v
```

The CLI tests use local mocks. The benchmark tests validate fixtures and the format for paired results. None of these commands requires an API key.
