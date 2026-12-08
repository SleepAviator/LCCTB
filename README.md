# Long Context Concurrent Throughput Benchmark

A measured comparison of Ollama Qwen3.8 MTP BF16 and Qwen4 BF16 and Q4_K_M at 1, 2, 4, 8 and 16 concurrent requests. Open [the report](index.html) in a browser.

## Results

| Concurrent sessions | **Qwen4** BF16 aggregate TPS | **Qwen4** Q4_K_M aggregate TPS | **Qwen4** BF16 median TTFT (s) | **Qwen4** Q4_K_M median TTFT (s) |
|---:|---:|---:|---:|---:|
| 1 | 25.94 | 32.77 | 0.56 | 0.41 |
| 2 | 27.50 | 31.66 | 1.09 | 1.11 |
| 4 | 50.86 | 60.99 | 1.98 | 1.50 |
| 8 | 85.24 | 56.71 | 2.48 | 3.29 |
| 16 | 29.96 | 49.04 | 22.55 | 9.21 |


| Concurrent sessions | **Qwen3.8** 27B MTP BF16 aggregate TPS | **Qwen3.8** median TTFT (s) |
|---:|---:|---:|
| 1 | 14.40 | 1.42 |
| 2 | 10.88 | 3.99 |
| 4 | 10.41 | 3.62 |
| 8 | 18.91 | 9.10 |
| 16 | 36.71 | 13.19 |

Aggregate TPS is median group output tokens per wall-clock second across three runs. TTFT is median time to first token per request. These results use the same synthetic prompt repeatedly (14,835 tokens for Qwen4; 14,823 for Qwen3.8) and include prompt-cache effects.

## What was measured

Each request used the same synthetic prompt (14,835 tokens for Qwen4, 14,823 for Qwen3.8), a 32,768-token context limit and up to 128 generated tokens. Each model and concurrency level ran three groups after a short warmup. Aggregate output TPS is total generated tokens divided by the elapsed wall time from the first request start to the last completion in that group. Median TTFT and latency are calculated across individual requests. All 279 requests completed.

**Interpretation:** Requests repeated the same prompt, and Ollama could reuse prompt cache. Results include warm repeated-context behavior and do not represent independently cold conversations, agent-task success, or coding quality. Outputs were short and variable. Group variability was substantial; inspect the ranges in the report.

## Hardware and models

- Four NVIDIA A100 PCIe GPUs, 40 GiB each, driver 580.178.04
- Intel Xeon Gold 6248R, 96 logical CPUs, 251 GiB system RAM
- Ollama 0.40.21, isolated server, `OLLAMA_NUM_PARALLEL=16`, `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_SCHED_SPREAD=1`, CUDA v12 backend
- An existing background service occupied approximately 840 MiB on one GPU
- `qwen3.8:27b-mtp-bf16` — digest `197257101a8c1b63edbaba1cf030f60396b15d11a604b29806546b837b3b5e57`
- `qwen4:35b-a3b-bf16` — digest `4e15af4fac86adaf03a8f4749eca36438e280d748196703ce119f1ee44fe17d4`
- `qwen4:latest` Q4_K_M — digest `2590105c1e3ff8b0af8a47323af2ad954b1d4d547ff93b56ec765f9967d397cd`

## Reproduce

Install the model tags above and verify their digests. Start an isolated Ollama server with 16 parallel slots and sufficient memory. Set `OLLAMA_URL` if the server is not at `http://127.0.0.1:11515`, then run `python3 harness.py`. For Qwen3.8, run `BENCHMARK_MODELS=qwen3.8:27b-mtp-bf16 python3 harness.py`. The harness sends synthetic requests, changes model residency, and writes CSV and protocol output in its own directory. Run only when the GPUs are available for the workload.

## Files and privacy

`runs.csv` and `qwen38-runs.csv` contain request-level timings. `qwen38-gpu-samples.csv` records Qwen3.8 GPU samples. `gpu_samples.csv` contains sampled GPU memory, utilization and power. Their timestamps are seconds relative to the first measured request, preserving intervals without exposing wall-clock times. `summary.csv` contains the report values. The raw machine-specific service log is excluded.
