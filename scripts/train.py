"""LoRA fine-tuning of Qwen3-0.6B on a CPU (4 cores is enough). Plain PyTorch loop, no trainer.

    python scripts/train.py --base /path/or/hub-id --out adapter --epochs 2
"""

import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hindesk.model import BASE, load, prompt_text  # noqa: E402
from hindesk.prompts import messages  # noqa: E402


def rows(path):
    return [json.loads(x) for x in open(path, encoding="utf-8")]


def support_example(tok, r):
    return prompt_text(tok, messages(r["message"], r["facts"])), json.dumps(r["answer"], ensure_ascii=False)


def plain_example(tok, r):
    """Rows with ready-made prompt and answer (used by the public benchmark)."""
    return prompt_text(tok, [{"role": "user", "content": r["prompt"]}]), r["target"]


def encode(tok, pairs):
    out = []
    for prompt, answer in pairs:
        p = tok(prompt)["input_ids"]
        a = tok(answer)["input_ids"] + [tok.eos_token_id]
        out.append((p + a, [-100] * len(p) + a))  # learn the answer only, not the prompt
    return out


def collate(items, pad):
    width = max(len(i) for i, _ in items)
    ids = torch.tensor([i + [pad] * (width - len(i)) for i, _ in items])
    labels = torch.tensor([y + [-100] * (width - len(y)) for _, y in items])
    mask = torch.tensor([[1] * len(i) + [0] * (width - len(i)) for i, _ in items])
    return ids, labels, mask


def batches(data, size, rng):
    """Similar lengths together, so little time is spent on padding."""
    order = sorted(range(len(data)), key=lambda i: len(data[i][0]) + rng.random() * 12)
    groups = [order[i:i + size] for i in range(0, len(order), size)]
    rng.shuffle(groups)
    return groups


def loss_fn(model, ids, labels, mask):
    """Cross-entropy on answer tokens. Logits are computed for those positions only, which saves time."""
    hidden = model.get_base_model().model(input_ids=ids, attention_mask=mask).last_hidden_state
    target = labels[:, 1:]
    keep = target != -100
    logits = model.get_base_model().lm_head(hidden[:, :-1][keep]).float()
    return torch.nn.functional.cross_entropy(logits, target[keep])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--train", default=str(ROOT / "data/train.jsonl"))
    ap.add_argument("--dev", default=str(ROOT / "data/dev.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "adapter"))
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--log", default="")
    a = ap.parse_args()

    from peft import LoraConfig, get_peft_model

    torch.manual_seed(7)
    rng = random.Random(7)
    model, tok = load(None, a.base)
    model = get_peft_model(model, LoraConfig(
        r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.0, task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    for p in model.parameters():
        if p.requires_grad:
            p.data = p.data.float()  # small LoRA updates need full precision
    train, dev = rows(a.train), rows(a.dev)
    if a.limit:
        train = train[:a.limit]
    make = plain_example if "prompt" in train[0] else support_example
    train_x, dev_x = (encode(tok, [make(tok, r) for r in d]) for d in (train, dev))
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=a.lr, weight_decay=0.01)
    per_epoch = math.ceil(len(train_x) / a.batch)
    total = int(per_epoch * a.epochs)
    warm = max(1, total // 20)

    def dev_loss():
        model.eval()
        with torch.no_grad():
            vals = [loss_fn(model, *collate(dev_x[i:i + 16], tok.pad_token_id)).item() for i in range(0, len(dev_x), 16)]
        model.train()
        return sum(vals) / len(vals)

    history, step, start = [{"step": 0, "dev_loss": dev_loss()}], 0, time.time()
    log = {"base": "Qwen/Qwen3-0.6B", "train_rows": len(train_x), "epochs": a.epochs, "batch": a.batch, "lr": a.lr,
           "rank": a.rank, "trainable_params": sum(p.numel() for p in params), "threads": torch.get_num_threads(),
           "steps": total, "history": history}
    print("start", history, "steps", total, flush=True)
    model.train()
    running = []
    while step < total:
        for group in batches(train_x, a.batch, rng):
            if step >= total:
                break
            lr = a.lr * min((step + 1) / warm, 0.5 * (1 + math.cos(math.pi * max(0, step - warm) / (total - warm))))
            for g in opt.param_groups:
                g["lr"] = lr
            with torch.autocast("cpu", dtype=torch.bfloat16):
                loss = loss_fn(model, *collate([train_x[i] for i in group], tok.pad_token_id))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            opt.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            running.append(loss.item())
            if step % 25 == 0 or step == total:
                h = {"step": step, "train_loss": round(sum(running) / len(running), 4),
                     "minutes": round((time.time() - start) / 60, 1)}
                running = []
                if step % 125 == 0 or step == total:
                    h["dev_loss"] = round(dev_loss(), 4)
                    model.save_pretrained(a.out)
                history.append(h)
                print(h, flush=True)
    log["minutes"] = round((time.time() - start) / 60, 1)

    # Half-precision copy: half the file size, same answers after loading in bf16.
    from safetensors.torch import load_file, save_file

    f = Path(a.out) / "adapter_model.safetensors"
    save_file({k: v.to(torch.bfloat16) for k, v in load_file(f).items()}, f, metadata={"format": "pt"})
    cfg = Path(a.out) / "adapter_config.json"
    c = json.loads(cfg.read_text())
    c["base_model_name_or_path"] = "Qwen/Qwen3-0.6B"
    cfg.write_text(json.dumps(c, indent=2) + "\n")
    (Path(a.out) / "README.md").unlink(missing_ok=True)
    Path(a.log or Path(a.out) / "training_log.json").write_text(json.dumps(log, indent=1) + "\n")


if __name__ == "__main__":
    main()
