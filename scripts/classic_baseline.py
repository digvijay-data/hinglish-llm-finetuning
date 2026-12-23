"""How far does a classifier without any LLM get? Word and letter counts + logistic regression, request type only."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from public_benchmark import classic  # noqa: E402


def rows(split):
    data = [json.loads(x) for x in open(ROOT / f"data/{split}.jsonl", encoding="utf-8")]
    return [{"prompt": "request: " + r["message"], "target": r["answer"]["intent"]} for r in data]


test = rows("test")
right = sum(p == r["target"] for p, r in zip(classic(rows("train"), test), test))
result = {"messages": len(test), "intent_accuracy": round(right / len(test), 4)}
(ROOT / "results/classic_baseline.json").write_text(json.dumps(result) + "\n")
print(result)
