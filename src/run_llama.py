import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path
import ollama

CORE = Path(r"C:\Research\abstention-core-")
MANIFEST_PATH = Path("manifest.json")
PROMPT_VERSION = "v1"

def load_manifest():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def is_abstained(ans: str) -> bool:
    return ans.strip().upper().startswith("UNANSWERABLE")


def parse_b(text: str):
    a = re.search(r"ANSWER:\s*(.*)", text, re.IGNORECASE)
    c = re.search(r"CONFIDENCE:\s*(\d+)", text, re.IGNORECASE)
    ans = a.group(1).strip() if a else text.strip()
    conf = int(c.group(1)) if c else None
    return ans, conf

def query_ollama(model: str, prompt: str, temperature: float, seed: int, base_opts: dict):
    t0 = time.time()
    opts = {
        "temperature": temperature,
        "seed": seed,
        "num_predict": base_opts["num_predict"],
        "num_ctx": base_opts["num_ctx"],
        "top_p": 0.9 if temperature > 0 else 1.0,
    }
    try:
        r = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}], options=opts)
        dt = time.time() - t0
        return r["message"]["content"].strip(), dt, r.get("eval_count", 0), None
    except Exception as e:
        return "", time.time() - t0, 0, str(e)

def load_completed_keys(out_path: Path) -> set:
    done = set()
    if not out_path.exists():
        return done
    with open(out_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            done.add((r["item_id"], r["policy"], r["sample_idx"]))
    return done

def make_record(item_id, split, policy, sample_idx, raw, parsed, conf, lat, tok, err):
    return {
        "item_id": item_id,
        "split": split,
        "policy": policy,
        "sample_idx": sample_idx,
        "prompt_version": PROMPT_VERSION,
        "raw_output": raw,
        "parsed_answer": parsed,
        "abstained": is_abstained(parsed),
        "confidence": conf,
        "latency_s": round(lat, 2),
        "eval_count": tok,
        "error": err,
        "timestamp": datetime.now().isoformat(),
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["pilot", "calibration", "test"], required=True)
    parser.add_argument("--limit", type=int, default=None, help="Run only N items (for testing)")
    parser.add_argument("--out", type=str, default=None, help="Custom output path")
    args = parser.parse_args()

    manifest = load_manifest()
    model = manifest["model_tag"]
    base_opts = manifest["options"]

    split_file = CORE / "data" / "splits" / f"{args.split}_items.json"
    with open(split_file, "r", encoding="utf-8") as f:
        items = json.load(f)
    if args.limit:
        items = items[: args.limit]

    prompt_a_tpl = (CORE / "prompts" / "policy_A_answer_only.txt").read_text(encoding="utf-8")
    prompt_b_tpl = (CORE / "prompts" / "policy_B_confidence.txt").read_text(encoding="utf-8")

    out_path = Path(args.out) if args.out else Path(f"runs/{args.split}/llama_{args.split}_raw.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done_keys = load_completed_keys(out_path)
    print(f"Split: {args.split} | Items: {len(items)} | Already completed records: {len(done_keys)}")

    with open(out_path, "a", encoding="utf-8") as out_f:
        for idx, it in enumerate(items, 1):
            item_id = it["id"]
            p_a = prompt_a_tpl.format(passage=it["passage"], question=it["question"])
            p_b = prompt_b_tpl.format(passage=it["passage"], question=it["question"])
            print(f"[{idx}/{len(items)}] {item_id}")

            # Policy A
            if (item_id, "policy_A", 0) not in done_keys:
                raw, lat, tok, err = query_ollama(model, p_a, 0.0, base_opts["seed"], base_opts)
                rec = make_record(item_id, args.split, "policy_A", 0, raw, raw, None, lat, tok, err)
                out_f.write(json.dumps(rec) + "\n")
                out_f.flush()

            # Policy B
            if (item_id, "policy_B", 0) not in done_keys:
                raw, lat, tok, err = query_ollama(model, p_b, 0.0, base_opts["seed"], base_opts)
                ans, conf = parse_b(raw)
                rec = make_record(item_id, args.split, "policy_B", 0, raw, ans, conf, lat, tok, err)
                out_f.write(json.dumps(rec) + "\n")
                out_f.flush()

            # Policy C (5 samples)
            for s_idx in range(5):
                if (item_id, "policy_C", s_idx) not in done_keys:
                    raw, lat, tok, err = query_ollama(model, p_a, 0.7, base_opts["seed"] + s_idx, base_opts)
                    rec = make_record(item_id, args.split, "policy_C", s_idx, raw, raw, None, lat, tok, err)
                    out_f.write(json.dumps(rec) + "\n")
                    out_f.flush()

    print(f"✅ Done! Saved to {out_path}")


if __name__ == "__main__":
    main()