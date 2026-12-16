import json
import sys
from collections import Counter
from pathlib import Path

REQUIRED_KEYS = {
    "item_id", "split", "policy", "sample_idx", "prompt_version",
    "raw_output", "parsed_answer", "abstained", "confidence",
    "latency_s", "eval_count", "error", "timestamp"
}

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("runs/week3_smoke_test.jsonl")
rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]

assert len(rows) > 0, "File is empty!"

per_item = Counter()
for i, r in enumerate(rows, 1):
    missing = REQUIRED_KEYS - set(r.keys())
    assert not missing, f"Row {i} missing keys: {missing}"
    assert isinstance(r["abstained"], bool), f"Row {i}: abstained must be bool"
    assert r["policy"] in {"policy_A", "policy_B", "policy_C"}, f"Row {i}: bad policy"
    if r["policy"] == "policy_B" and r["confidence"] is not None:
        assert 0 <= r["confidence"] <= 100, f"Row {i}: confidence out of range"
    assert r["error"] is None, f"Row {i} has error: {r['error']}"
    per_item[r["item_id"]] += 1

bad_counts = {k: v for k, v in per_item.items() if v != 7}
assert not bad_counts, f"Items without 7 records: {bad_counts}"

print(f"✅ Schema validation PASSED for {path}!")
print(f"   Total rows: {len(rows)} | Items: {len(per_item)} (all 7/7 records) | Errors: 0")