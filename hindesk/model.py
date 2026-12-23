"""Load Qwen3-0.6B, with or without the trained adapter, and generate answers on a CPU."""

from __future__ import annotations

import json
import os
from pathlib import Path

BASE = os.environ.get("BASE_MODEL", "Qwen/Qwen3-0.6B")
ADAPTER = Path(__file__).resolve().parent.parent / "adapter"


def load(adapter: str | Path | None = ADAPTER, base: str = BASE):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(base, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(base, dtype=torch.bfloat16)
    if adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, str(adapter))
    model.eval()
    # Greedy decoding: same message, same answer.
    model.generation_config.do_sample = False
    model.generation_config.temperature = model.generation_config.top_p = model.generation_config.top_k = None
    return model, tok


def prompt_text(tok, chat: list[dict]) -> str:
    return tok.apply_chat_template(chat, tokenize=False, add_generation_prompt=True, enable_thinking=False)


def generate(model, tok, chats: list[list[dict]], max_new_tokens: int = 160) -> list[str]:
    import torch

    batch = tok([prompt_text(tok, c) for c in chats], return_tensors="pt", padding=True)
    with torch.inference_mode():
        out = model.generate(**batch, max_new_tokens=max_new_tokens, pad_token_id=tok.pad_token_id)
    return tok.batch_decode(out[:, batch["input_ids"].shape[1]:], skip_special_tokens=True)


def parse(text: str) -> dict | None:
    """The first JSON object in the output, or None. Code fences are tolerated so base models are not punished."""
    start = text.find("{")
    if start < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) else None
