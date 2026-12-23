# Data

| File | Rows | What it is |
|---|---:|---|
| `handwritten/test.tsv` | 209 | Test messages, each written by hand. Fixed in the first commit, before any training. |
| `handwritten/dev.tsv` | 57 | Hand-written messages for checking progress during training. |
| `handwritten/item_names.tsv` | 30 | Hand-written messages that name the item ("mera saree kab aayega"), added before the second training round. |
| `train.jsonl` | 3,000 | Built by `scripts/build_data.py` from 493 phrases, with common Hinglish spellings (`nahi`, `nhi`, `nai`), typos and fillers added. |
| `dev.jsonl`, `test.jsonl`, `item_names.jsonl` | 57, 209, 30 | The hand-written messages joined with a made-up order. |
| `public/*.jsonl` | 2,993 / 200 / 1,000 | From Google's [Hinglish-TOP](https://github.com/google-research-datasets/Hinglish-TOP-Dataset), human-annotated part (Apache-2.0). Dev and test are random samples. |

**No customer data.** Orders, names of items, dates and amounts are invented.

**Labels.** The action is never typed by hand. It comes from the store policy in `hindesk/policy.py`, using the request
type and the order state. The reply comes from the wording in `scripts/replies.py`, filled with facts from the order.

**Leak check.** Training phrases too close to a dev or test message are dropped. `build_report.json` lists the 13 that were.
