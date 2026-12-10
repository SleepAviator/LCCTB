# Long Context Concurrent Throughput Benchmark

A measured comparison of Ollama Qwen3.8 MTP BF16 and Qwen4 BF16 and Q4_K_M at 1, 2, 4, 8 and 16 concurrent requests. The [earlier 15K report](index.html) remains available.

## 256K-context results: four A100 GPUs

Each session was allocated **262,144 tokens**. The synthetic input measured **259,035 tokens for Qwen4** and **259,023 for Qwen3.8** on both paths, leaving about 3,100 tokens of context headroom. Output was capped at 128 tokens. Values are aggregate generated tokens divided by group wall time; cold TTFT is median time to first token in seconds. Model loading was completed before timing.

| Model | Sessions | llama-server cold TPS | llama-server repeat TPS | llama-server cold TTFT (s) | Ollama cold TPS | Ollama repeat TPS | Ollama cold TTFT (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Qwen4** Q4_K_M | 1 | 1.38 | 39.03 | 45 | 0.57 | 24.31 | 104 |
| **Qwen4** Q4_K_M | 2 | 1.32 | 15.17 | 69 | 0.70 | 18.97 | 141 |
| **Qwen4** Q4_K_M | 4 | 1.32 | 10.82 | 118 | 0.64 | 2.09 | 248 |
| **Qwen4** Q4_K_M | 8 | 1.28 | 2.61 | 218 | 0.54 | — | 512 |
| **Qwen4** Q4_K_M | 16 | — | — | — | — | — | — |
| **Qwen4** BF16 | 1 | 0.32 | 30.61 | 191 | 0.10 | 17.60 | 601 |
| **Qwen4** BF16 | 2 | 0.33 | 15.83 | 292 | 0.19 | 5.93 | 468 |
| **Qwen4** BF16 | 4 | 0.34 | 14.63 | 485 | — | — | — |
| **Qwen4** BF16 | 8 | 0.36 | 2.04 | 965 | — | — | — |
| **Qwen4** BF16 | 16 | — | — | — | — | — | — |
| **Qwen3.8** MTP BF16 | 1 | 0.44 | 10.62 | 92 | 0.12 | 6.51 | 361 |
| **Qwen3.8** MTP BF16 | 2 | 0.38 | 17.16 | 166 | 0.15 | 17.48 | 432 |
| **Qwen3.8** MTP BF16 | 4 | 0.44 | 22.24 | 233 | 0.12 | 17.63 | 882 |
| **Qwen3.8** MTP BF16 | 8 | — | — | — | — | — | — |
| **Qwen3.8** MTP BF16 | 16 | — | — | — | — | — | — |

A dash means no complete measurement, not zero throughput. The direct server could not allocate the 256K context at 16 sessions for either Qwen4 variant, or at 8 or 16 sessions for Qwen3.8. Ollama loaded 16 quantized sessions with 256K per slot, but that group was stopped unfinished to honor the deadline. Ollama also loaded eight Qwen3.8 slots with only 42 of 66 layers on GPU; the group was stopped unfinished to prioritize other settings. Remaining missing Ollama cells were not completed within the available test window.

The first group at each setting is cold for its newly started server; repeat values are the median of the completed later groups (one or two). Each group sends identical synthetic prompts, so repeat results include prefix-cache reuse and cache eviction; they are not a benchmark of independent conversations or coding quality. Request outputs vary in length. The reported short-output end-to-end TPS includes prompt processing, queuing and generation, and is not decode-only speed. The existing HTML report and harness cover the earlier 15K tests; temporary 256K test files were removed after the run.

Both paths used the four A100 40 GiB GPUs, with approximately 840 MiB occupied by existing background processes on one GPU. Ollama 0.40.21 ran in an isolated server with GPU spreading, automatic MTP; it loaded a multimodal component for Qwen4. The standalone `llama-server` was the one bundled with the same release, without a separately configured MTP draft. Ollama adjusted batch sizes at higher concurrency. These settings and cache behavior differ, so the figures compare configured serving paths, not pure API overhead.

## Earlier results: approximately 15K-token inputs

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

## Earlier 15K methodology

Each request used the same synthetic prompt (14,835 tokens for Qwen4, 14,823 for Qwen3.8), a 32,768-token context limit and up to 128 generated tokens. Each model and concurrency level ran three groups after a short warmup. Aggregate output TPS is total generated tokens divided by the elapsed wall time from the first request start to the last completion in that group. Median TTFT and latency are calculated across individual requests. All 279 requests completed.

**Interpretation:** Requests repeated the same prompt, and Ollama could reuse prompt cache. Results include warm repeated-context behavior and do not represent independently cold conversations, agent-task success, or coding quality. Outputs were short and variable. Group variability was substantial; inspect the ranges in the report.

## Earlier 15K hardware and models

- Four NVIDIA A100 PCIe GPUs, 40 GiB each, driver 580.178.04
- Intel Xeon Gold 6248R, 96 logical CPUs, 251 GiB system RAM
- Ollama 0.40.21, isolated server, `OLLAMA_NUM_PARALLEL=16`, `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_SCHED_SPREAD=1`, CUDA v12 backend
- An existing background service occupied approximately 840 MiB on one GPU
- `qwen3.8:27b-mtp-bf16` — digest `197257101a8c1b63edbaba1cf030f60396b15d11a604b29806546b837b3b5e57`
- `qwen4:35b-a3b-bf16` — digest `4e15af4fac86adaf03a8f4749eca36438e280d748196703ce119f1ee44fe17d4`
- `qwen4:latest` Q4_K_M — digest `2590105c1e3ff8b0af8a47323af2ad954b1d4d547ff93b56ec765f9967d397cd`

## Reproduce the earlier 15K benchmark

Install the model tags above and verify their digests. Start an isolated Ollama server with 16 parallel slots and sufficient memory. Set `OLLAMA_URL` if the server is not at `http://127.0.0.1:11515`, then run `python3 harness.py`. For Qwen3.8, run `BENCHMARK_MODELS=qwen3.8:27b-mtp-bf16 python3 harness.py`. The harness sends synthetic requests, changes model residency, and writes CSV and protocol output in its own directory. Run only when the GPUs are available for the workload.

## Files and privacy

`runs.csv` and `qwen38-runs.csv` contain request-level timings. `qwen38-gpu-samples.csv` records Qwen3.8 GPU samples. `gpu_samples.csv` contains sampled GPU memory, utilization and power. Their timestamps are seconds relative to the first measured request, preserving intervals without exposing wall-clock times. `summary.csv` contains the report values. The raw machine-specific service log is excluded.
