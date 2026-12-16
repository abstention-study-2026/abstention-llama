# Week 4 Report — Researcher 2 (Llama 3.1 8B Freeze)

**Date:** 2026-12-02  
**Freeze Tag:** `llama-v1.0-freeze`  
**Core Freeze:** `v1.0-freeze` (commit `be5a7dd`)

## 1. Data & Prompts Freeze (`abstention-core-`)
- Froze `prompts/policy_A_answer_only.txt` and `prompts/policy_B_confidence.txt`.
- Froze `pilot_items.json` (50), `calibration_items.json` (200), and `test_items.json` (300).
- Generated `data/splits/checksums.sha256` and updated `data/README.md`.

## 2. Llama Config Freeze (`manifest.json`)
- **Model & Quantization:** `llama3.1:8b` (`46e0c10c039e`, `Q4_K_M`)
- **Decoding:** `num_ctx=2048`, `num_predict=48`, `seed=42`; Policy A/B `temp=0.0`, Policy C `temp=0.7, top_p=0.9, n=5`
- **Prompts:** `v1` locked with full SHA-256 hashes.

## 3. Output Schema Smoke Test
- Ran `scratch/validate_schema.py` on `runs/week3_smoke_test.jsonl`.
- **Result:** 21/21 records passed all `log_schema.md` field, type, range, and 7-records-per-item checks (`0` errors).