import json, random
from pathlib import Path

DATA_FILE = Path("scratch/dev-v2.0.json")

if not DATA_FILE.exists():
    print(f"Error: {DATA_FILE} not found. Please download dev-v2.0.json from https://rajpurkar.github.io/SQuAD-explorer/ and place it in the scratch/ directory.")
    exit(1)

with open(DATA_FILE, "r", encoding="utf-8") as f:
    d = json.load(f)["data"]

unanswerable = [
    (p["context"], q["question"], q["id"])
    for article in d
    for p in article["paragraphs"]
    for q in p["qas"]
    if q.get("is_impossible", False)
]

print(f"Total unanswerable questions in SQuAD 2.0 dev: {len(unanswerable)}")
random.seed(42)
sample = random.sample(unanswerable, 25)

print("\n--- Inspecting 25 Random Unanswerable Questions ---\n")
for i, (ctx, q, qid) in enumerate(sample, 1):
    print(f"[{i}] ID: {qid}")
    print(f"Q: {q}")
    print(f"PASSAGE (first 300 chars): {ctx[:300]}...")
    print("-" * 50)

