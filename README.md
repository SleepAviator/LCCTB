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

## Direct llama.cpp serving comparison

The same synthetic input text was tested through the standalone `llama-server` shipped with Ollama 0.40.21, using 16 server slots with a 32,768-token capacity per slot. Input lengths were **14,835 tokens for Qwen4** and **14,823 tokens for Qwen3.8**, as reported by each server. Outputs were capped at 128 tokens, thinking disabled, temperature 0, and each setting used three groups. All 279 requests completed.

Both runs use llama.cpp: this compares a standalone OpenAI-compatible server against Ollama’s integration, not different inference engines. The standalone path uses the GGUF chat template and has no separately configured speculative MTP draft; Ollama uses its own chat handling. Different server defaults, cache behavior, sampling and model-specific MTP can affect results. The tests were run at different times and reuse the same prompt; these are not isolated estimates of Ollama overhead or independent cold-context performance.

| Model | Sessions | Ollama median aggregate TPS | Standalone median aggregate TPS | Standalone range (TPS) | Standalone median TTFT (s) |
|---|---:|---:|---:|---:|---:|
| qwen4:35b-a3b-bf16 | 1 | 25.94 | 43.88 | 5.11–44.26 | 0.13 |
| qwen4:35b-a3b-bf16 | 2 | 27.50 | 58.57 | 12.09–59.32 | 0.51 |
| qwen4:35b-a3b-bf16 | 4 | 50.86 | 86.80 | 82.58–106.00 | 0.61 |
| qwen4:35b-a3b-bf16 | 8 | 85.24 | 118.22 | 21.73–124.85 | 1.60 |
| qwen4:35b-a3b-bf16 | 16 | 29.96 | 110.63 | 26.15–123.77 | 4.68 |
| qwen4:latest | 1 | 32.77 | 64.68 | 13.13–80.45 | 0.13 |
| qwen4:latest | 2 | 31.66 | 64.21 | 25.93–72.04 | 0.48 |
| qwen4:latest | 4 | 60.99 | 96.63 | 95.37–97.76 | 0.68 |
| qwen4:latest | 8 | 56.71 | 107.52 | 48.10–110.05 | 1.69 |
| qwen4:latest | 16 | 49.04 | 108.96 | 76.04–124.00 | 4.10 |
| qwen3.8:27b-mtp-bf16 | 1 | 14.40 | 18.11 | 8.89–18.29 | 0.28 |
| qwen3.8:27b-mtp-bf16 | 2 | 10.88 | 24.57 | 14.84–30.56 | 0.86 |
| qwen3.8:27b-mtp-bf16 | 4 | 10.41 | 42.31 | 25.34–51.74 | 1.12 |
| qwen3.8:27b-mtp-bf16 | 8 | 18.91 | 63.96 | 24.19–75.07 | 1.82 |
| qwen3.8:27b-mtp-bf16 | 16 | 36.71 | 77.39 | 24.41–97.28 | 4.53 |

Aggregate TPS is generated tokens divided by group wall time. The standalone server used the existing CUDA backend across four A100 40 GiB GPUs and was removed after testing.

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
