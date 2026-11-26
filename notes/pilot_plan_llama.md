# Pilot Plan - Researcher 2 (Llama-3.1-8B-Instruct)

Date: 2026-11-16
Assigned Model: `llama3.1:8b` (Digest: `46e0c10c039e`, Quantization: `Q4_K_M`)

---

## 1. Pilot Scope & Design
- **Number of items:** 50 items (25 answerable, 25 unanswerable) from SQuAD 2.0 dev set.
- **Conditions evaluated per item:**
  1. Policy A: Direct Answer (Temperature = 0.0, 1 generation)
  2. Policy B: Verbal Confidence (Temperature = 0.0, 1 generation)
  3. Policy C: Self-Consistency (Temperature = 0.7, Top-p = 0.9, 5 generations)
- **Total model calls per item:** $1 + 1 + 5 = 7$ generations.
- **Total pilot calls:** $50 \times 7 = 350$ generations.

---

## 2. Timing & Budget Estimate (Based on Day 3 Smoke Test Data)

From our warm smoke test measurements on the Intel i7-11390H:
- **Policy A (Direct Answer):** ~3.7 seconds per item (short answer, ~3–5 tokens).
- **Policy B (Verbal Confidence):** ~6.0 seconds per item (answer + confidence score, ~13–15 tokens).
- **Policy C (Self-Consistency, 5 samples):** $5 \times 3.7\text{s} \approx 18.5$ seconds per item.
- **Total time per question across all 3 policies:** $3.7\text{s} + 6.0\text{s} + 18.5\text{s} \approx 28.2$ seconds.
- **Weighted average seconds per generation:** $\frac{28.2\text{s}}{7} \approx 4.03$ seconds (we use **4.5s** as a safe upper bound).

### Time Calculations:

* **Formula:**
  $$\text{Total Hours} = \frac{\text{Questions} \times 7 \times \text{Seconds Per Gen}}{3600}$$

* **Pilot Run (50 items):**
  $$\text{Total Pilot Time} = \frac{50 \times 7 \times 4.5\,\text{s}}{3600} = \frac{1575}{3600} \approx \mathbf{0.44\,\text{hours}}\;(\approx \mathbf{26\,\text{minutes}})$$

* **Main Run — 500 items:**
  $$\text{Total Time} = \frac{500 \times 7 \times 4.5\,\text{s}}{3600} = \frac{15750}{3600} \approx \mathbf{4.38\,\text{hours}}$$

* **Main Run — 600 items (if target expanded):**
  $$\text{Total Time} = \frac{600 \times 7 \times 4.5\,\text{s}}{3600} = \frac{18900}{3600} \approx \mathbf{5.25\,\text{hours}}$$

*(Conclusion: The full 500-item main experiment will take ~4.4 hours on your laptop, which is completely practical and can easily be split into two 2.2-hour sessions).*

---

## 3. Log Schema (Shared JSON Lines)
Each generation record saved to `runs/pilot/llama_pilot.jsonl` will contain:
- `question_id`: Unique SQuAD question ID.
- `model`: `llama3.1:8b`
- `policy`: `policy_A`, `policy_B`, or `policy_C`
- `sample_idx`: 0 for A and B; 0..4 for C
- `raw_output`: Exact text returned by Ollama
- `parsed_answer`: Extracted answer string (or "UNANSWERABLE")
- `confidence_score`: Stated confidence (0–100) for Policy B, null for others
- `latency_seconds`: Wall-clock execution time
- `eval_tokens`: Tokens generated
- `timestamp`: ISO-8601 timestamp

---

## 4. Predeclared Fallback Rule
> **Trigger:** If `llama3.1:8b` experiences memory exhaustion crashes (exceeding 15.7 GB RAM) or consistently exceeds 12.0 seconds per generation during the pilot, Researcher 2 will switch to `llama3.2:3b` before the Week 2 protocol freeze.

