import json, random
from pathlib import Path

DEV_PATH = Path("scratch/dev-v2.0.json")
SPLITS_DIR = Path(r"C:\Research\abstention-core-\data\splits")
PILOT_PATH = SPLITS_DIR / "pilot_items.json"
CAL_PATH = SPLITS_DIR / "calibration_items.json"
TEST_PATH = SPLITS_DIR / "test_items.json"

# 1. Load existing pilot IDs so we never overlap with them
with open(PILOT_PATH, "r", encoding="utf-8") as f:
    pilot_items = json.load(f)
pilot_ids = {item["id"] for item in pilot_items}
print(f"Loaded {len(pilot_ids)} pilot IDs to exclude.")

# 2. Load SQuAD 2.0 dev set
with open(DEV_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)["data"]

answerable = []
unanswerable = []

for article in data:
    for p in article["paragraphs"]:
        context = p["context"]
        for q in p["qas"]:
            qid = q["id"]
            if qid in pilot_ids:
                continue  # Skip pilot items!

            is_impossible = q.get("is_impossible", False)
            item = {
                "id": qid,
                "is_impossible": is_impossible,
                "question": q["question"],
                "passage": context,
                "answers": [] if is_impossible else [a["text"] for a in q.get("answers", [])],
            }
            if is_impossible:
                unanswerable.append(item)
            else:
                answerable.append(item)

print(f"Remaining pool: {len(answerable)} answerable, {len(unanswerable)} unanswerable.")

# 3. Deterministic sampling (seed 2026)
random.seed(2026)
ans_pool = random.sample(answerable, 250)      # 100 cal + 150 test
unans_pool = random.sample(unanswerable, 250)  # 100 cal + 150 test

cal_items = ans_pool[:100] + unans_pool[:100]
test_items = ans_pool[100:] + unans_pool[100:]

random.seed(101)
random.shuffle(cal_items)
random.seed(202)
random.shuffle(test_items)

# 4. Strict zero-overlap check
cal_ids = {x["id"] for x in cal_items}
test_ids = {x["id"] for x in test_items}
assert len(pilot_ids & cal_ids) == 0, "Overlap between pilot and calibration!"
assert len(pilot_ids & test_ids) == 0, "Overlap between pilot and test!"
assert len(cal_ids & test_ids) == 0, "Overlap between calibration and test!"

# 5. Save to abstention-core-
with open(CAL_PATH, "w", encoding="utf-8") as f:
    json.dump(cal_items, f, indent=2, ensure_ascii=False)

with open(TEST_PATH, "w", encoding="utf-8") as f:
    json.dump(test_items, f, indent=2, ensure_ascii=False)

print(f"✅ Wrote {len(cal_items)} items to {CAL_PATH}")
print(f"✅ Wrote {len(test_items)} items to {TEST_PATH}")
print("✅ Verified 0 overlap across Pilot (50), Calibration (200), and Test (300).")