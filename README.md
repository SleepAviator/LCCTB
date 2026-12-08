# Long Context Concurrent Throughput Benchmark

A measured comparison of Ollama Qwen4 BF16 and Q4_K_M at 1, 2, 4, 8 and 16 concurrent requests. Open [the report](index.html) in a browser.

## What was measured

Each request used a 14,835-token synthetic prompt, a 32,768-token context limit and up to 128 generated tokens. Each model and concurrency level ran three groups after a short warmup. Aggregate output TPS is total generated tokens divided by the elapsed wall time from the first request start to the last completion in that group. Median TTFT and latency are calculated across individual requests. All 186 requests completed.

**Interpretation:** Requests repeated the same prompt, and Ollama could reuse prompt cache. Results include warm repeated-context behavior and do not represent independently cold conversations, agent-task success, or coding quality. Outputs were short and variable. Group variability was substantial; inspect the ranges in the report.

## Hardware and models

- Four NVIDIA A100 PCIe GPUs, 40 GiB each, driver 580.178.04
- Intel Xeon Gold 6248R, 96 logical CPUs, 251 GiB system RAM
- Ollama 0.40.21, isolated server, `OLLAMA_NUM_PARALLEL=16`, `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_SCHED_SPREAD=1`, CUDA v12 backend
- An existing background service occupied approximately 840 MiB on one GPU
- `qwen4:35b-a3b-bf16` — digest `4e15af4fac86adaf03a8f4749eca36438e280d748196703ce119f1ee44fe17d4`
- `qwen4:latest` Q4_K_M — digest `2590105c1e3ff8b0af8a47323af2ad954b1d4d547ff93b56ec765f9967d397cd`

## Reproduce

Install the model tags above and verify their digests. Start an isolated Ollama server with 16 parallel slots and sufficient memory. Set `OLLAMA_URL` if the server is not at `http://127.0.0.1:11515`, then run `python3 harness.py`. The harness sends synthetic requests, changes model residency, and writes CSV and protocol output in its own directory. Run only when the GPUs are available for the workload.

## Files and privacy

`runs.csv` contains request-level timings. `gpu_samples.csv` contains sampled GPU memory, utilization and power. Their timestamps are seconds relative to the first measured request, preserving intervals without exposing wall-clock times. `summary.csv` contains the report values. The raw machine-specific service log is excluded.
