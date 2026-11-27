import json,re,time
from pathlib import Path
from datetime import datetime
import ollama

CORE = Path(r"C:\Research\abstention-core-")
ITEMS_FILE = CORE / "data" / "splits" / "pilot_items.json"
OUTPUT_FILE = Path("runs/pilot/llama_pilot_raw.jsonl")

MODEL = "llama3.1:8b"
PROMPT_A_FILE = CORE / "prompts" / "policy_A_answer_only.txt"
PROMPT_B_FILE = CORE / "prompts" / "policy_B_confidence.txt"

def parse_b(text):
    a = re.search(r"ANSWER:\s*(.*)", text, re.IGNORECASE)
    c = re.search(r"CONFIDENCE:\s*(\d+)", text, re.IGNORECASE)
    ans = a.group(1).strip() if a else text
    conf = int(c.group(1)) if c else None
    return ans, conf

def query_ollama(prompt,temperature,seed):
    t0 = time.time()
    opts = {
        "temperature": temperature,
        "seed": seed,
        "num_predict": 48,
        "num_ctx": 2048,
        "top_p": 0.9 if temperature > 0 else 1.0
    }
    try:
        r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}], options=opts)
        dt = time.time() - t0
        return r["message"]["content"].strip(), dt, r.get("eval_count", 0), None
    except Exception as e:
        return "", time.time() - t0, 0, str(e)

def main():
    with open(ITEMS_FILE, "r", encoding="utf-8") as f:
        items = json.load(f)
    prompt_a_tpl = PROMPT_A_FILE.read_text(encoding="utf-8")
    prompt_b_tpl = PROMPT_B_FILE.read_text(encoding="utf-8")
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    out_f = open(OUTPUT_FILE, "w", encoding="utf-8")
    total = len(items)
    print(f"Starting Pilot Run on {total} items with {MODEL}...")
    print(f"Total generations to run: {total} items x 7 calls = {total * 7} calls.\n")
    start_time = time.time()
    for idx, it in enumerate(items, 1):
        item_id = it["id"]
        passage = it["passage"]
        question = it["question"]
        print(f"[{idx}/{total}] Processing item {item_id}...")
        # ---------------------------------------------------------
        # 1. Policy A: Direct Answer (1 call, temp = 0.0)
        # ---------------------------------------------------------
        p_a = prompt_a_tpl.format(passage=passage, question=question)
        raw_a, lat_a, tok_a, err_a = query_ollama(p_a, temperature=0.0, seed=42)
        rec_a = {
            "item_id": item_id,
            "model": MODEL,
            "policy": "policy_A",
            "sample_idx": 0,
            "raw_output": raw_a,
            "parsed_answer": raw_a,
            "confidence": None,
            "latency_s": round(lat_a, 2),
            "eval_count": tok_a,
            "error": err_a,
            "timestamp": datetime.now().isoformat()
        }
        out_f.write(json.dumps(rec_a) + "\n")
        out_f.flush()
        # ---------------------------------------------------------
        # 2. Policy B: Verbal Confidence (1 call, temp = 0.0)
        # ---------------------------------------------------------
        p_b = prompt_b_tpl.format(passage=passage, question=question)
        raw_b, lat_b, tok_b, err_b = query_ollama(p_b, temperature=0.0, seed=42)
        ans_b, conf_b = parse_b(raw_b)
        rec_b = {
            "item_id": item_id,
            "model": MODEL,
            "policy": "policy_B",
            "sample_idx": 0,
            "raw_output": raw_b,
            "parsed_answer": ans_b,
            "confidence": conf_b,
            "latency_s": round(lat_b, 2),
            "eval_count": tok_b,
            "error": err_b,
            "timestamp": datetime.now().isoformat()
        }
        out_f.write(json.dumps(rec_b) + "\n")
        out_f.flush()
        # ---------------------------------------------------------
        # 3. Policy C: Self-Consistency (5 calls, temp = 0.7)
        # ---------------------------------------------------------
        for s_idx in range(5):
            # Different seed per sample to ensure stochastic variety
            raw_c, lat_c, tok_c, err_c = query_ollama(p_a, temperature=0.7, seed=42 + s_idx)
            rec_c = {
                "item_id": item_id,
                "model": MODEL,
                "policy": "policy_C",
                "sample_idx": s_idx,
                "raw_output": raw_c,
                "parsed_answer": raw_c,
                "confidence": None,
                "latency_s": round(lat_c, 2),
                "eval_count": tok_c,
                "error": err_c,
                "timestamp": datetime.now().isoformat()
            }
            out_f.write(json.dumps(rec_c) + "\n")
            out_f.flush()
    out_f.close()
    total_duration = round((time.time() - start_time) / 60, 1)
    print(f"\n✅ Pilot complete! Total wall-clock time: {total_duration} minutes.")
    print(f"Results saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()


