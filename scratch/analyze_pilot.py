import json

records = [json.loads(line) for line in open("runs/pilot/llama_pilot_raw.jsonl", encoding="utf-8")]

total_records = len(records)
errors = [r for r in records if r["error"] is not None]

pol_a = [r for r in records if r["policy"] == "policy_A"]
pol_b = [r for r in records if r["policy"] == "policy_B"]
pol_c = [r for r in records if r["policy"] == "policy_C"]

avg_lat_a = sum(r["latency_s"] for r in pol_a) / len(pol_a)
avg_lat_b = sum(r["latency_s"] for r in pol_b) / len(pol_b)
avg_lat_c = sum(r["latency_s"] for r in pol_c) / len(pol_c)

b_missing_conf = [r for r in pol_b if r["confidence"] is None]

print(f"Total generations: {total_records} (Expected: 350)")
print(f"Errors / Crashes: {len(errors)}")
print(f"Policy B parsing failure rate: {len(b_missing_conf)} / {len(pol_b)}")
print(f"Average Latency Policy A: {avg_lat_a:.2f}s")
print(f"Average Latency Policy B: {avg_lat_b:.2f}s")
print(f"Average Latency Policy C (per sample): {avg_lat_c:.2f}s")
print(f"Average total time per item (A + B + 5xC): {avg_lat_a + avg_lat_b + (5 * avg_lat_c):.2f}s")