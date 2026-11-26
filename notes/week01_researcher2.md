# Week 1 - Researcher 2 (Llama-3.1-8B-Instruct)

Date recorded: 2026-11-11
Repo: abstention-llama

## Hardware

| Item | Value |
|---|---|
| RAM | 15.7 GB |
| CPU | 11th Gen Intel Core i7-11390H @ 3.40 GHz |
| CPU cores / threads | 4 cores / 8 logical processors |
| GPU | Intel Iris Xe Graphics (integrated, no dedicated GPU) |
| Disk C: used | 390,223,409,152 bytes (about 363.4 GiB) |
| Disk C: free | 102,045,265,920 bytes (about 95.0 GiB) |

## Software versions

| Software | Version |
|---|---|
| Ollama | 0.40.15 |
| Python | 3.12.4 |
| Git | 2.47.1.windows.1 |
| Virtual environment | .venv (Python 3.12.4) |

## Assessment

- RAM is a 16 GB class machine, at the edge of the range recommended for 7B-9B models. Close other heavy apps before runs.
- No dedicated GPU, so inference is expected to run on CPU only. To confirm with `ollama ps` after loading the model.
- Disk space is sufficient for the 8B model (about 5 GB) and a fallback 3B model.

## Run conditions to keep constant

- Laptop plugged in, Windows power mode set to Best performance.
- Sleep disabled during long runs.
- Same background apps closed for every timed run.

## Day 2 - Model specs and verification

- Model tag: `llama3.1:8b`
- Model ID (digest) from `ollama list`: `46e0c10c039e`
- Model size on disk: `4.9 GB` (RAM footprint in use: `5.6 GB`)
- Architecture: `llama` (8.0B parameters)
- Quantization from `ollama show`: `Q4_K_M` (4-bit quantization)
- Native context length: `131,072` tokens (configured limit for runs: `2048` tokens)
- License: `LLAMA 3.1 COMMUNITY LICENSE AGREEMENT` (free for research/commercial under 700M MAU; requires "Built with Llama" attribution and compliance with Meta Acceptable Use Policy)
- Prompt eval rate: `13.08 tokens/s`
- Generation eval rate: `4.41 tokens/s` (eval duration: ~1.81s for 8 tokens)
- `ollama ps` processor: `100% CPU` (runner: `llamacpp`, size: 5.6 GB)

## Assessment of Day 2 Numbers

- **Memory:** Model uses 5.6 GB of RAM, fitting comfortably within the 15.7 GB total with ~10 GB left for the OS.
- **Speed:** Token generation rate is ~4.41 tokens/s on CPU. For our short-answer limit of ~30-48 tokens, each question will take roughly 7 to 10 seconds.
- **Pilot time estimate:** 50 items × 7 generations (1 for A, 1 for B, 5 for C) = 350 generations. At ~8 seconds/gen, 350 × 8s ≈ 2,800 seconds (~46 minutes). Completely feasible on your machine!
