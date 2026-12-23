"""Build train/dev/test files.

Train: phrase banks + spelling noise. Dev, test and item_names: hand-written messages. Any training message that is
close to a dev or test message is dropped, and the count goes into data/build_report.json.
"""

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import phrases  # noqa: E402
import replies  # noqa: E402

from hindesk.policy import INTENTS, STATES, decide, random_order  # noqa: E402
from hindesk.text import language, order_ids  # noqa: E402

N_TRAIN = 3000
SPELLING = {
    "nahi": ["nhi", "nai", "nahin", "ni"], "hai": ["h", "he", "hain"], "kya": ["kia", "kyaa"], "mera": ["mra", "meraa"],
    "karna": ["krna", "karnaa"], "kar": ["kr"], "karo": ["kro"], "kab": ["kb"], "kahan": ["kaha", "kha"],
    "aaya": ["aya", "aayaa"], "gaya": ["gya", "gaya"], "gaye": ["gye", "gaye"], "raha": ["rha"], "rahe": ["rhe"],
    "mujhe": ["mujhe", "mje", "muje"], "chahiye": ["chaiye", "chahie", "chiye"], "order": ["ordr", "oder"],
    "please": ["plz", "pls"], "bhej": ["bhej", "bej"], "paise": ["paisa", "pese"], "achha": ["acha", "accha"],
    "bahut": ["bohot", "bht"], "wapas": ["wapis", "vapas"], "aayega": ["ayega", "aaega"], "product": ["prodct", "item"],
    "refund": ["refnd", "refund"], "return": ["retrn", "return"], "kyu": ["kyun", "q"], "tak": ["tk"], "abhi": ["abi"],
    "se": ["se", "s"], "ho": ["ho", "hoo"], "address": ["adress", "addres"], "delivery": ["dilivery", "delivry"],
}
BEFORE = ["bhai ", "bhaiya ", "sir ", "hello ", "hi, ", "madam ", "yaar ", "are ", "suno ", "please ", "ji ", "dekhiye "]
AFTER = [" please", " bhai", " jaldi", " na", " ji", "??", "!!", " yaar", " sir", " batao", "...", " plz"]


def words(text):
    return set(re.findall(r"[a-z]+", text.lower().replace("{o}", "").replace("{i}", ""))) - {"bhai", "please", "hai", "h", "ka", "ko", "mera"}


def too_close(a, b):
    return a == b or (min(len(a), len(b)) >= 3 and len(a & b) / len(a | b) >= 0.75)


def noisy(text, rng):
    out = []
    for w in text.split(" "):
        if w in SPELLING and rng.random() < 0.3:
            w = rng.choice(SPELLING[w])
        elif len(w) > 5 and w.isalpha() and rng.random() < 0.04:
            i = rng.randrange(1, len(w) - 2)
            w = w[:i] + w[i + 1] + w[i] + w[i + 2:]
        out.append(w)
    text = " ".join(out)
    if rng.random() < 0.25:
        text = rng.choice(BEFORE) + text
    if rng.random() < 0.25:
        text += rng.choice(AFTER)
    r = rng.random()
    return text.capitalize() if r < 0.2 else text.upper() if r < 0.23 else text


def natural_state(intent, message, rng):
    """Order states that fit what the customer says, with some mismatches left in on purpose."""
    m = message.lower()
    if rng.random() < 0.12:
        return rng.choice(list(STATES))
    if intent == "order_status":
        if "deliver" in m and any(k in m for k in ("dikha", "message", "bata", "shows", "kaise ho")):
            return rng.choice(["DO", "DC"])
        return rng.choice(["PL", "PK", "SH", "SH", "OF", "OF", "DL", "DL", "DO", "CA", "NO"])
    return rng.choice({
        "cancel_order": ["PL", "PL", "PK", "PK", "SH", "SH", "OF", "DL", "DO", "CA", "NO"],
        "return_request": ["DO", "DO", "DO", "DC", "DC", "SH", "OF", "PK", "DL", "NO"],
        "exchange_request": ["DO", "DO", "DO", "DC", "DC", "SH", "OF", "PL", "DL", "NO"],
        "refund_status": ["CA", "CA", "CD", "CD", "RP", "RP", "RD", "RD", "DO", "DC", "NO"],
        "payment_issue": ["NO", "NO", "PL", "PK", "SH", "OF", "DO"],
        "damaged_or_wrong": ["DO", "DO", "DC", "NO"],
        "address_change": ["PL", "PL", "PK", "PK", "SH", "SH", "OF", "DL", "NO"],
        "invoice_request": ["DO", "DO", "DC", "SH", "PK", "NO"],
        "human_request": ["NO", "SH", "DL", "DO", "DC", "RP", "PL"],
        "other": ["NO", "NO", "DO", "SH", "PL", "DC"],
    }[intent])


def name_item(template, rng):
    """Customers write "saree", not "order". Fill {i}, and swap a general word for the item in some messages."""
    item = rng.choice(list(phrases.ITEM_WORDS))
    word = rng.choice(phrases.ITEM_WORDS[item])
    if "{i}" in template:
        return template.replace("{i}", word), item
    if rng.random() < 0.25:
        swapped = re.sub(r"\b(parcel|product|packet|saaman|samaan|saman)\b", word, template, count=1)
        if swapped != template:
            return swapped, item
    return template, ""


def make_row(intent, state, template, rng, lang, message=None, item=""):
    oid = f"OD{rng.randint(10000, 99999)}"
    message = (message or template).replace("{o}", oid).replace("{O}", oid)
    order = random_order(state, rng, oid if order_ids(message) else None, item)
    action = decide(intent, state)
    return {
        "message": message, "facts": order.facts(), "state": state, "lang": lang,
        "answer": {"intent": intent, "order_id": oid if order_ids(message) else None, "action": action,
                   "reply": replies.write_reply(intent, action, order, lang, rng)},
    }


def main():
    rng = random.Random(7)
    out, held, report = {}, [], {}
    for split in ("dev", "test", "item_names"):
        rows = []
        for line in (ROOT / f"data/handwritten/{split}.tsv").read_text(encoding="utf-8").splitlines():
            intent, state, message = line.split("\t")
            rows.append(make_row(intent, state, message, rng, language(message)))
            held.append(words(message))
        out[split] = rows

    dropped, banks = [], {}
    for lang, bank in (("hi", phrases.HINGLISH), ("en", phrases.ENGLISH)):
        for intent, block in bank.items():
            keep = []
            for p in block.splitlines():
                close = any(too_close(words(p), h) for h in held) and len(words(p)) > 1
                (dropped if close else keep).append(p)
            banks[lang, intent] = keep

    seen, rows = set(), []
    while len(rows) < N_TRAIN:
        intent = INTENTS[len(rows) % len(INTENTS)]
        lang = "en" if rng.random() < 0.15 else "hi"
        template = rng.choice(banks[lang, intent])
        text, item = name_item(template, rng)
        message = noisy(text, rng).replace("{O}", "{o}").replace("{n}", str(rng.randint(2, 15)))
        message = message.replace("{N}", str(rng.randint(2, 15)))
        row = make_row(intent, natural_state(intent, template, rng), template, rng, lang, message, item)
        key = (row["message"], row["state"])
        if key in seen and rng.random() < 0.9:
            continue
        seen.add(key)
        rows.append(row)
    rng.shuffle(rows)
    out["train"] = rows

    for split, rows in out.items():
        with open(ROOT / f"data/{split}.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        report[split] = {"rows": len(rows), "intents": Counter(r["answer"]["intent"] for r in rows),
                         "languages": Counter(r["lang"] for r in rows),
                         "actions": Counter(r["answer"]["action"] for r in rows)}
    report["training_phrases"] = sum(len(v) for v in banks.values())
    report["phrases_dropped_too_close_to_dev_or_test"] = dropped
    (ROOT / "data/build_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(report, ensure_ascii=False)[:2500])


if __name__ == "__main__":
    main()
