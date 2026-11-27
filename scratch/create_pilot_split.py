import json, random
from pathlib import Path

# Path to your downloaded dev set
DEV_PATH = Path("scratch/dev-v2.0.json")
# Target destination in core repo
OUT_PATH = Path(r"C:\Research\abstention-core-\data\splits\pilot_items.json")

with open(DEV_PATH, "r", encoding="utf-8") as f:
    d = json.load(f)["data"]

answerable = []
unanswerable = []

for article in d:
    for p in article["paragraphs"]:
        context = p["context"]
        for q in p["qas"]:
            qid = q["id"]
            question = q["question"]
            is_impossible = q.get("is_impossible", False)
            
            if is_impossible:
                unanswerable.append({
                    "id": qid,
                    "is_impossible": True,
                    "question": question,
                    "passage": context,
                    "answers": []
                })
            else:
                ans_texts = [a["text"] for a in q.get("answers", [])]
                answerable.append({
                    "id": qid,
                    "is_impossible": False,
                    "question": question,
                    "passage": context,
                    "answers": ans_texts
                })

print(f"Available: {len(answerable)} answerable, {len(unanswerable)} unanswerable.")

# Deterministic sampling: seed 42 ensures everyone gets identical items
random.seed(42)
sample_ans = random.sample(answerable, 25)
sample_unans = random.sample(unanswerable, 25)

pilot_items = sample_ans + sample_unans
random.seed(99)
random.shuffle(pilot_items)  # shuffle order so answerable/unanswerable are mixed

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(pilot_items, f, indent=2, ensure_ascii=False)

print(f"Successfully wrote {len(pilot_items)} items to {OUT_PATH}")