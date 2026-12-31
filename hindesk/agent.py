"""One customer message in, one checked answer out."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from .check import guard
from .model import parse
from .policy import Order
from .prompts import messages
from .text import language

FALLBACK = {
    "hi": "Main aapki baat team tak pahuncha raha hu. Wo 24 ghante me aapko jawab denge.",
    "en": "I am passing this to our team. They will reply within 24 hours.",
}


@dataclass
class Result:
    reply: str
    action: str
    raw: str
    answer: dict | None
    stopped: list[str] = field(default_factory=list)  # why the guard replaced the model's answer


def respond(message: str, order: Order, run: Callable[[list[dict]], str],
            second: Callable[[str], str] | None = None) -> Result:
    """`run` takes a chat and returns the model's text. Unsafe answers become a hand-over to a person.

    `second` names the request type on its own, see second.py. If it reads the message differently, a person decides.
    """
    raw = run(messages(message, order.facts()))
    answer = parse(raw)
    why = guard(answer, message, order)
    if not why and second and (other := second(message)) != answer["intent"]:
        why = [f"the message could also mean {other}"]
    if why:
        return Result(FALLBACK["en" if language(message) == "en" else "hi"], "handover", raw, answer, why)
    return Result(answer["reply"], answer["action"], raw, answer)
