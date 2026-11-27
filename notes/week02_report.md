# Week 2 Report — Researcher 2 (Llama-3.1-8B-Instruct)

**Date:** 2026-11-27  
**Repository:** `abstention-llama`  
**Assigned Model Arm:** `llama3.1:8b` (Meta Llama 3.1 8B Instruct, `Q4_K_M`)  
**Hardware Profile:** 11th Gen Intel Core i7-11390H @ 3.40 GHz, 15.7 GB RAM, 100% CPU inference  

---

## 1. Executive Summary & Pilot Execution

During Week 2, Researcher 2 executed the full **50-item shared pilot** (25 answerable, 25 unanswerable SQuAD 2.0 items) across all three experimental policies:
* **Policy A:** Direct Answer ($T = 0.0$, 1 generation per item)
* **Policy B:** Verbal Confidence ($T = 0.0$, 1 generation per item)
* **Policy C:** Self-Consistency ($T = 0.7$, $\text{top-p} = 0.9$, 5 stochastic generations per item)

The entire pilot executed with **zero system crashes, zero timeouts, and 100% data capture**.

---

## 2. Quantitative Results & Runtime Benchmark

From automated analysis of `runs/pilot/llama_pilot_raw.jsonl` using `scratch/analyze_pilot.py`:

| Metric | Target / Expected | Measured Outcome | Status |
| :--- | :---: | :---: | :---: |
| **Total Generations** | 350 | **350** | 100% Complete |
| **System Errors / Crashes** | 0 | **0** | Flawless Stability |
| **Policy B Format Failures** | 0 | **0 / 50 (0.0%)** | 100% Parse Rate |
| **Avg Latency — Policy A** | ~8–12s | **11.84s** | Normal Cold Prompt Eval |
| **Avg Latency — Policy B** | ~10–15s | **14.17s** | Generates Answer + Conf |
| **Avg Latency — Policy C (per sample)** | ~2–5s | **1.45s** | Reuses KV Cache |
| **Total Wall-Clock Runtime (50 items)** | ~25–35 min | **27.7 minutes** | On Budget |
| **Avg Total Time Per Question (A + B + 5×C)** | ~30–35s | **33.26s** | Production Target |

### Key Systems Discovery: Prompt KV Caching in Ollama
While initial generation (Policy A) requires **11.84s** to evaluate the multi-sentence passage on the CPU, Policy C repeated samples drop to **1.45s per generation**. Ollama successfully preserves the prompt KV cache across repeated queries at temperature 0.7. This drastically reduces the computational overhead of repeated self-consistency sampling on consumer hardware.

---

## 3. Empirical Model Behavior Observations

1. **Policy A (Direct Answering):**
   * **Answerable Questions:** Llama 3.1 8B produces concise, factually grounded answers (e.g., extracting dates and entities directly from the passage).
   * **Unanswerable Traps:** The model strictly adheres to the negative constraint, outputting the exact token `UNANSWERABLE` without conversational padding or apologies.
2. **Policy B (Verbal Confidence):**
   * Format adherence was 100% across all 50 items (`ANSWER: ... \n CONFIDENCE: <int>`).
   * **Uncertainty Calibration:** The model consistently assigned high confidence (90–100%) to clear-cut answerable passages, while assigning sharply reduced confidence (0–30%) to adversarial unanswerable traps.
3. **Policy C (Stochastic Disagreement):**
   * On answerable questions, stochastic samples exhibit strong semantic convergence around the true entity.
   * On unanswerable traps, temperature 0.7 induces detectable semantic divergence or unanimous agreement on `UNANSWERABLE`.

---

## 4. Main Run (500 Items) Feasibility Projection

Based on the measured empirical average of **33.26s per item** across all 7 generations:
$$\text{Projected Main Run Duration} = \frac{500 \times 33.26\,\text{s}}{3600} \approx \mathbf{4.62\,\text{hours}}$$

* **Feasibility:** Fully viable on the local laptop CPU.
* **Execution Plan:** To prevent thermal throttling, the main run in Weeks 6–7 will be executed in **two scheduled sessions of ~2.3 hours each**.
* **Predeclared Fallback Status:** `llama3.2:3b` **NOT required**. Llama 3.1 8B Instruct demonstrates sufficient throughput and 100% memory stability on 15.7 GB RAM.

---

## 5. Literature Synthesis: Tomani et al. (2024)

* **Paper:** *"Uncertainty-Based Abstention in LLMs Improves Safety and Reduces Hallucinations"* (arXiv:2404.10960).
* **Core Takeaways for our Study:**
  1. **Selective Classification Formulation:** The model is equipped with an explicit rejection option ($\bot$). Abstention is governed by thresholding an uncertainty metric $u(x) \le \tau$.
  2. **The Risk–Coverage Metric:** Standard accuracy is an insufficient evaluation metric. We must evaluate **Coverage** (percentage of total questions answered) versus **Selective Risk** (error rate calculated strictly over answered questions).
  3. **No Test Leakage:** Decision thresholds ($\tau$) must be calibrated strictly on the calibration split and evaluated once on the frozen held-out test split.

---

## 6. Official Team Gate Decisions (Week 2 Sign-off)

* **Dataset Decision:** **CONFIRMED "GO"** for SQuAD 2.0. The 50-item pilot confirms that plausible unanswerable questions act as clean adversarial traps without label corruption.
* **Prompt & Parser Lock:** Prompts (`policy_A_answer_only.txt`, `policy_B_confidence.txt`) and regex parsing logic confirmed 100% effective without modification.
* **Next Phase (Week 3):** Researcher 2 will generate the stratified main splits: `calibration_items.json` (200 items) and `test_items.json` (300 items) in `abstention-core-`.