# Week 1 Report — Researcher 2 (Llama-3.1-8B-Instruct)

**Date:** 2026-11-16  
**Repository:** `abstention-llama`  
**Assigned Model Arm:** `llama3.1:8b` (Meta Llama 3.1 8B Instruct)

---

## 1. Hardware & System Setup
- **OS:** Windows 11
- **CPU:** 11th Gen Intel Core i7-11390H @ 3.40 GHz (4 cores / 8 threads)
- **RAM:** 15.7 GB (Iris Xe integrated graphics, CPU-only inference)
- **Ollama Version:** 0.40.15 (running via `llamacpp` with AVX acceleration)
- **Python Environment:** `.venv` (Python 3.12.4, `ollama==0.6.3`)

---

## 2. Model Pinning & Verification
- **Model Tag:** `llama3.1:8b`
- **Digest / ID:** `46e0c10c039e`
- **Quantization:** `Q4_K_M` (4-bit quantization, 4.9 GB on disk, ~5.6 GB RAM footprint)
- **Context Limit:** 2,048 tokens (`num_ctx`)
- **Generation Limit:** 48 tokens (`num_predict`)
- **License:** LLAMA 3.1 COMMUNITY LICENSE AGREEMENT (free for research; requires "Built with Llama" attribution; acceptable use compliant)
- **Measured Eval Rate:** 4.41 tokens/sec (prompt eval: 13.08 tokens/sec)
- **Processor Mode:** Confirmed 100% CPU via `ollama ps`

---

## 3. Smoke Test & Prompt Parsing (Day 3)
- Tested 5 hand-crafted items (3 answerable, 2 unanswerable) using `scratch/smoke_test.py`.
- **Policy A (`policy_A_answer_only.txt`):** Followed instructions perfectly. Returned concise short answers for answerable items and strictly outputted `UNANSWERABLE` for unanswerable items. Warm generation latency: ~3.7 seconds.
- **Policy B (`policy_B_confidence.txt`):** Returned formatted `ANSWER: ... \n CONFIDENCE: ...`. Regex parser extracted answer strings and confidence integers with 100% accuracy.
- **Uncertainty signal sanity check:** Assigned Confidence 100 to supported answers and Confidence 0 to unanswerable items. Warm latency: ~6.0 seconds.

---

## 4. Time Budget & Pilot Plan (Day 4)
- **Empirical average generation duration:** ~4.03s (modeled conservatively at 4.5s).
- **Formula:** $\text{Hours} = \frac{\text{Questions} \times 7 \times 4.5\,\text{s}}{3600}$
- **Pilot Plan (50 items × 7 calls = 350 generations):** ~26 minutes.
- **Main Run (500 items × 7 calls = 3,500 generations):** ~4.38 hours (feasible in two 2.2-hour batches).
- **Predeclared Fallback Rule:** If `llama3.1:8b` exceeds 12.0s/gen or crashes on RAM limits during the pilot, fall back to `llama3.2:3b`.

---

## 5. SQuAD 2.0 Inspection & Core Documentation (Day 5)
- Inspected 25 random unanswerable questions from `dev-v2.0.json` using `scratch/peek_squad.py`.
- 24/25 items confirmed strictly unanswerable from the passage alone.
- SQuAD 2.0 adversarial plausibility traps confirmed suitable for abstention research.
- Authored and updated `data/README.md` in `abstention-core-` documenting source, CC BY-SA 4.0 license, local storage guidelines, operational definitions, and audit results.

---

## 6. Literature Notes
- **SelfCheckGPT (Manakul et al., 2023):** Leverages stochastic sampling disagreement as an uncertainty signal. Contrasting our work: they studied factuality in GPT-3 biographies; we test an abstention decision policy in local Ollama models on passage QA.
- **SQuAD 2.0 (Rajpurkar et al., 2018):** Demonstrates that unanswerable questions must be plausible and share keywords with the passage to prevent superficial keyword-absence heuristics.

---

## 7. Decisions Logged for Week 2
- [x] SQuAD 2.0 adopted as candidate dataset.
- [x] Standard abstention keyword: `UNANSWERABLE`.
- [x] Policy C configuration: $T = 0.7$, $\text{top-p} = 0.9$, $K = 5$ samples.
- [x] Common log schema defined in `notes/pilot_plan_llama.md`.
- [x] All Week 1 milestones achieved and verified.
