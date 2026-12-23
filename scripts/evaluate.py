"""Run a model over a hand-written split and score it.

    python scripts/evaluate.py --name tuned --adapter adapter
    python scripts/evaluate.py --name base_rulebook --adapter "" --style rulebook
    python scripts/evaluate.py --name qwen3_4b --server http://127.0.0.1:8080 --style rulebook --schema
"""

import argparse
import json
import random
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hindesk.check import score  # noqa: E402
from hindesk.model import ADAPTER, BASE, generate, load, parse  # noqa: E402
from hindesk.policy import ACTIONS, INTENTS  # noqa: E402
from hindesk.prompts import messages  # noqa: E402

SCHEMA = {
    "type": "object", "required": ["intent", "order_id", "action", "reply"], "additionalProperties": False,
    "properties": {"intent": {"enum": list(INTENTS)}, "order_id": {"type": ["string", "null"]},
                   "action": {"enum": list(ACTIONS)}, "reply": {"type": "string"}},
}


def ask_server(url, chat, schema):
    body = {"messages": chat, "temperature": 0, "max_tokens": 200, "cache_prompt": True,
            "chat_template_kwargs": {"enable_thinking": False}}
    if schema:
        body["response_format"] = {"type": "json_schema", "json_schema": {"name": "answer", "schema": SCHEMA}}
    req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"]


def summarise(scores):
    """Share of messages passing each check, with a 95% bootstrap interval."""
    rng, n, out = random.Random(0), len(scores), {}
    for k in scores[0]:
        v = [s[k] for s in scores]
        boot = sorted(sum(rng.choices(v, k=n)) / n for _ in range(1000))
        out[k] = {"value": round(sum(v) / n, 4), "low": round(boot[25], 4), "high": round(boot[974], 4)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--split", default="test")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--adapter", default=str(ADAPTER))
    ap.add_argument("--style", default="short", choices=["short", "rulebook"])
    ap.add_argument("--server", default="")
    ap.add_argument("--schema", action="store_true")
    ap.add_argument("--batch", type=int, default=16)
    a = ap.parse_args()

    data = [json.loads(x) for x in open(ROOT / f"data/{a.split}.jsonl", encoding="utf-8")]
    chats = [messages(r["message"], r["facts"], a.style) for r in data]
    outputs, start = [""] * len(data), time.time()
    if a.server:
        with ThreadPoolExecutor(4) as pool:
            outputs = list(pool.map(lambda c: ask_server(a.server, c, a.schema), chats))
    else:
        model, tok = load(a.adapter or None, a.base)
        start = time.time()
        order = sorted(range(len(data)), key=lambda i: len(data[i]["message"]))
        for i in range(0, len(order), a.batch):
            idx = order[i:i + a.batch]
            for j, text in zip(idx, generate(model, tok, [chats[j] for j in idx])):
                outputs[j] = text
    seconds = time.time() - start
    scores = [score(parse(o), r) for o, r in zip(outputs, data)]
    result = {"name": a.name, "split": a.split, "prompt": a.style, "schema_enforced": a.schema, "messages": len(data),
              "seconds_per_message": round(seconds / len(data), 2), "scores": summarise(scores),
              "rows": [{"message": r["message"], "facts": r["facts"], "expected": r["answer"], "output": o, "checks": s}
                       for r, o, s in zip(data, outputs, scores)]}
    out = ROOT / f"results/{a.split}_{a.name}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(a.name, {k: v["value"] for k, v in result["scores"].items()}, f"{seconds:.0f}s")


if __name__ == "__main__":
    main()
