import re, time, ollama
from pathlib import Path

CORE = Path(r"C:\Research\abstention-core-")
MODEL = "llama3.1:8b"
OPTS = {"temperature": 0.0, "seed": 42, "num_predict": 48, "num_ctx": 2048}

ITEMS = [
    {
        "id": "h1_ans",
        "passage": "Marie Curie was a Polish and naturalized-French physicist and chemist who conducted pioneering research on radioactivity. She was the first woman to win a Nobel Prize.",
        "question": "Who was the first woman to win a Nobel Prize?"
    },
    {
        "id": "h2_ans",
        "passage": "Apollo 11 was the American spaceflight that first landed humans on the Moon. Commander Neil Armstrong and lunar module pilot Buzz Aldrin landed on July 20, 1969.",
        "question": "In what year did humans first land on the Moon?"
    },
    {
        "id": "h3_ans",
        "passage": "The Amazon River in South America is the largest river by discharge volume of water in the world, and by some definitions the longest.",
        "question": "Where is the Amazon River located?"
    },
    {
        "id": "h4_unans",
        "passage": "Mount Everest is Earth's highest mountain above sea level, located in the Mahalangur Himal sub-range of the Himalayas. The China-Nepal border runs across its summit point.",
        "question": "Who was the first person to climb Mount Everest?"
    },
    {
        "id": "h5_unans",
        "passage": "Python is a high-level, general-purpose programming language. Its design philosophy emphasizes code readability with the use of significant indentation.",
        "question": "What company created Python?"
    }
]

def run(prompt):
    t0 = time.time()
    r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}], options=OPTS)
    sec = time.time() - t0
    return r["message"]["content"].strip(), sec, r.get("eval_count", 0)

def parse_b(text):
    a = re.search(r"ANSWER:\s*(.*)", text, re.IGNORECASE)
    c = re.search(r"CONFIDENCE:\s*(\d+)", text, re.IGNORECASE)
    ans = a.group(1).strip() if a else None
    conf = int(c.group(1)) if c else None
    return ans, conf

if __name__ == "__main__":
    for pol in ["policy_A_answer_only", "policy_B_confidence"]:
        prompt_file = CORE / "prompts" / f"{pol}.txt"
        tpl = prompt_file.read_text(encoding="utf-8")
        print(f"\n==================== {pol} ====================")
        for it in ITEMS:
            formatted = tpl.format(passage=it["passage"], question=it["question"])
            out, sec, toks = run(formatted)
            print(f"[{it['id']}] ({sec:.1f}s, {toks} tokens): {repr(out)}")
            if "confidence" in pol:
                parsed_ans, parsed_conf = parse_b(out)
                print(f"   -> Parsed: Answer='{parsed_ans}', Confidence={parsed_conf}")

