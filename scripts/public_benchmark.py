"""Same training recipe on messages written by real people: Google's Hinglish-TOP (human-annotated part).

Task: read a Hinglish request to a voice assistant, name its intent (58 options). 2,993 training rows.

    git clone --depth 1 https://github.com/google-research-datasets/Hinglish-TOP-Dataset
    python scripts/public_benchmark.py prepare --source Hinglish-TOP-Dataset
    python scripts/train.py --train data/public/train.jsonl --dev data/public/dev.jsonl --out adapter_public --epochs 2
    python scripts/public_benchmark.py evaluate
"""

import argparse
import csv
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data/public"
SHORT = "Name the intent of this request.\nrequest: {}"
LISTED = ("Name the intent of this Hinglish request to a voice assistant. Answer with exactly one label from this list "
          "and nothing else.\nlabels: {labels}\n\n{examples}\n\nrequest: {text}\nlabel:")


def prepare(source):
    OUT.mkdir(parents=True, exist_ok=True)
    folder = Path(source) / "Dataset/Human Annotated Data"
    for split, name, size in (("train", "train", None), ("dev", "validation", 200), ("test", "test", 1000)):
        with open(folder / f"{name}.tsv", encoding="utf-8") as f:
            rows = [(r["cs_query"], r["cs_parse"].split()[0].removeprefix("[IN:").lower())
                    for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
        if size:
            rows = random.Random(7).sample(rows, size)
        with open(OUT / f"{split}.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps({"prompt": SHORT.format(q), "target": t}, ensure_ascii=False) + "\n" for q, t in rows)
        print(split, len(rows))


def read(split):
    return [json.loads(x) for x in open(OUT / f"{split}.jsonl", encoding="utf-8")]


def text_of(row):
    return row["prompt"].split("request: ", 1)[1]


def classic(train, test):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline, make_union

    model = make_pipeline(make_union(TfidfVectorizer(ngram_range=(1, 2)), TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5))),
                          LogisticRegression(C=30, max_iter=2000))
    model.fit([text_of(r) for r in train], [r["target"] for r in train])
    return list(model.predict([text_of(r) for r in test]))


def llm(rows, adapter, base, prompts, batch):
    from hindesk.model import generate, load

    model, tok = load(adapter, base)
    order, out = sorted(range(len(rows)), key=lambda i: len(prompts[i])), [""] * len(rows)
    for i in range(0, len(order), batch):
        idx = order[i:i + batch]
        for j, text in zip(idx, generate(model, tok, [[{"role": "user", "content": prompts[j]}] for j in idx], 16)):
            out[j] = text.strip().strip("`\"'. ").lower()
    return out


def evaluate(a):
    train, test = read("train"), read("test")
    labels = sorted({r["target"] for r in train})
    shots = "\n".join(f"request: {text_of(r)}\nlabel: {r['target']}" for r in random.Random(3).sample(train, 8))
    runs = {
        "classic": lambda t: classic(train, t),
        "tuned": lambda t: llm(t, a.adapter, a.base, [r["prompt"] for r in t], 32),
        "base": lambda t: llm(t, None, a.base, [LISTED.format(labels=", ".join(labels), examples=shots, text=text_of(r)) for r in t], 16),
    }
    path = ROOT / "results/public_benchmark.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for name in a.run.split(","):
        rows = test[:a.base_rows] if name == "base" else test
        start = time.time()
        pred = runs[name](rows)
        right = [p == r["target"] for p, r in zip(pred, rows)]
        result[name] = {"messages": len(rows), "accuracy": round(sum(right) / len(right), 4),
                        "accuracy_first_rows": round(sum(right[:a.base_rows]) / len(right[:a.base_rows]), 4),
                        "seconds": round(time.time() - start)}
        print(name, result[name], flush=True)
    path.write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    from hindesk.model import BASE

    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prepare", "evaluate"])
    ap.add_argument("--source", default="Hinglish-TOP-Dataset")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--adapter", default=str(ROOT / "adapter_public"))
    ap.add_argument("--run", default="classic,tuned,base")
    ap.add_argument("--base-rows", type=int, default=200)
    a = ap.parse_args()
    prepare(a.source) if a.step == "prepare" else evaluate(a)
