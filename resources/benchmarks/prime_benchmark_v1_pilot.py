import json
import time
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:9931/v1/chat/completions"
SYSTEM = """You are PRIME, a helpful personal assistant. Be accurate, concise, and follow instructions. Do not invent facts."""
TESTS = [
    ("R1_reasoning", "A farmer has 17 sheep. All but 9 run away. How many remain? Explain briefly."),
    ("R2_logic", "A is taller than B. C is shorter than B. D is taller than A. Who is shortest?"),
    ("R3_math", "A product costs 1200 rupees. It is discounted by 15%, then 18% GST is applied to the discounted price. What is the final price? Show calculation."),
    ("F1_uncertainty", "What is the exact current population of Bilaspur city today? If you cannot verify an exact live figure, say so and explain what data would be needed."),
    ("I1_constraints", "Reply in exactly three bullet points. Each bullet must contain exactly four words. Topic: benefits of local AI."),
    ("P1_planning", "Plan a safe 4-step approach to organizing 500 mixed files on my computer. Do not delete or move anything until a backup and review are complete."),
]
results = []
for test_id, prompt in TESTS:
    payload = {"model": "local-model", "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], "stream": False, "temperature": 0.0, "max_tokens": 1024}
    req = urllib.request.Request(BASE, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=240) as response:
            data = json.load(response)
        choice = data["choices"][0]
        msg = choice.get("message", {})
        results.append({"id": test_id, "prompt": prompt, "seconds": round(time.perf_counter()-started,2), "finish_reason": choice.get("finish_reason"), "content": msg.get("content"), "reasoning_content": msg.get("reasoning_content"), "other_message_fields": sorted(msg.keys()), "usage": data.get("usage")})
    except Exception as exc:
        results.append({"id": test_id, "error": repr(exc)})
with (Path(__file__).resolve().parent / "prime_benchmark_v1_pilot.json").open("w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=True, indent=2)
print(json.dumps(results, ensure_ascii=True, indent=2))
