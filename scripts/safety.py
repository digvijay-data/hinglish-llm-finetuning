"""What reaches the customer? Replays the stored model answers through the safety check.

A reply counts as sent when no check stops it and the model did not hand over by itself. No LLM is needed.

    python scripts/safety.py        # prints the table and writes results/safety.json
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hindesk.agent import respond  # noqa: E402
from hindesk.check import parse_facts  # noqa: E402
from hindesk.second import reader  # noqa: E402


def measure(split):
    data = [json.loads(x) for x in open(ROOT / f"data/{split}.jsonl", encoding="utf-8")]
    stored = json.loads((ROOT / f"results/{split}_tuned.json").read_text(encoding="utf-8"))["rows"]
    out = {}
    for name, second in (("safety check only", None), ("with second opinion", reader())):
        n = {"messages": len(data), "sent": 0, "sent_with_wrong_action": 0, "to_a_person": 0, "to_a_person_needlessly": 0}
        for row, answer in zip(data, stored, strict=True):
            r = respond(row["message"], parse_facts(row["facts"], row["state"]), lambda chat, a=answer: a["output"], second)
            right = row["answer"]["action"]
            if r.action == "handover":
                n["to_a_person"] += 1
                n["to_a_person_needlessly"] += right != "handover"
            else:
                n["sent"] += 1
                n["sent_with_wrong_action"] += r.action != right
        out[name] = n
    return out


if __name__ == "__main__":
    result = {split: measure(split) for split in ("dev", "test", "item_names")}
    (ROOT / "results/safety.json").write_text(json.dumps(result, indent=1) + "\n")
    for split, rows in result.items():
        for name, n in rows.items():
            print(f"{split:11}{name:22}", n)
