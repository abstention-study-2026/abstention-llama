# Week 3 Report — Researcher 2 (Llama 3.1 8B)

**Date:** 2026-12-02  
**Model:** `llama3.1:8b` (`46e0c10c039e`, `Q4_K_M`)  
**Core Repo Commit:** `4941a5f`

---

## 1. Dataset Splits Finalized (`abstention-core-`)
Generated deterministic, zero-overlap splits from SQuAD 2.0 `dev-v2.0.json` using `scratch/create_main_splits.py`:
- **Pilot (`pilot_items.json`):** 50 items (25 answerable, 25 unanswerable)
- **Calibration (`calibration_items.json`):** 200 items (100 answerable, 100 unanswerable)
- **Test (`test_items.json`):** 300 items (150 answerable, 150 unanswerable)
- **Overlap Check:** Verified `0` shared IDs across all three splits.
- Updated `data/README.md` in `abstention-core-` and pushed on branch `r2-week3-splits`.

---

## 2. Production Runner & Manifest (`abstention-llama`)
- Built `src/run_llama.py` reading directly from `manifest.json`.
- Implemented all `protocol/log_schema.md` fields (`item_id`, `split`, `policy`, `sample_idx`, `prompt_version`, `raw_output`, `parsed_answer`, `abstained`, `confidence`, `latency_s`, `eval_count`, `error`, `timestamp`).
- Added `--split`, `--limit`, and **checkpoint/resume** support via `(item_id, policy, sample_idx)` deduplication.

---

## 3. Smoke Test & Verification (`runs/week3_smoke_test.jsonl`)
Tested `src/run_llama.py` on 3 calibration items (`57294279af94a219006aa20d`, `5a1c836ab4fb5d0018714639`, `57339eb9d058e614000b5ef7`):
- **Records Saved:** 21 / 21 (0 errors).
- **Resume Test:** Verified partial resume (`Already completed records: 1`) and full-skip (`Already completed records: 21`).
- **Key Qualitative Findings:**
  1. On `5a1c836ab4fb5d0018714639`, Policies A and C (5/5) abstained (`UNANSWERABLE`), whereas Policy B guessed `"Skirmish of the Brick Church"` with `CONFIDENCE: 100` (demonstrates Policy B overconfidence).
  2. On `57339eb9d058e614000b5ef7`, Policy C produced `"60 museums"` (3x) and `"60"` (2x) — flagged for Researcher 3's equivalence/normalization rules in `protocol/rubric.md` and `src/scoring.py`.

---

## 4. Week 3 Decision
- **Runner Status:** Approved / Ready for Week 4 freeze.