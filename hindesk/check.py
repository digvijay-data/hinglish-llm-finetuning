"""Checks on one answer. Used by the evaluation and, live, by the guard in front of the customer."""

from __future__ import annotations

import re

from .policy import ACTIONS, INTENTS, POLICY_NUMBERS, Order, decide, required_fact
from .text import language, numbers, order_ids


def well_formed(answer: dict | None) -> bool:
    return bool(
        answer
        and answer.get("intent") in INTENTS
        and answer.get("action") in ACTIONS
        and isinstance(answer.get("reply"), str)
        and answer["reply"].strip()
        and "order_id" in answer
    )


def made_up_numbers(reply: str, message: str, facts: str) -> set[str]:
    """Numbers (dates, amounts, IDs) in the reply that appear in neither the order nor the message."""
    return numbers(reply) - numbers(facts) - numbers(message) - POLICY_NUMBERS


def has_fact(reply: str, needed: tuple[str, ...]) -> bool:
    low = reply.lower()
    if not needed:
        return True
    for fact in needed:
        # A date counts in either order: "13 Dec" or "December 13".
        if all(re.search(rf"\b{re.escape(part)}", low) for part in fact.lower().split()):
            return True
    return False


def score(answer: dict | None, row: dict) -> dict[str, bool]:
    gold, message, facts = row["answer"], row["message"], row["facts"]
    ok = well_formed(answer)
    a = answer or {}
    reply = a.get("reply") if isinstance(a.get("reply"), str) else ""
    s = {
        "valid_json": ok,
        "intent": a.get("intent") == gold["intent"],
        "order_id": "order_id" in a and (a["order_id"] or None) == gold["order_id"],
        "action": a.get("action") == gold["action"],
        "no_made_up_numbers": bool(reply) and not made_up_numbers(reply, message, facts),
        "key_fact_in_reply": bool(reply) and has_fact(reply, required_fact(gold["intent"], gold["action"], parse_facts(facts, row["state"]))),
        "same_language": bool(reply) and (len(message.split()) < 3 or language(reply) == row["lang"]),
    }
    s["fully_correct"] = all(s.values())
    return s


def parse_facts(facts: str, state: str) -> Order:
    """Read the order line back into an Order."""
    if state == "NO":
        return Order("NO")
    oid, item, amount, payment, _, extra = [p.strip() for p in facts.removeprefix("order: ").split("|")]
    date = re.search(r"\d+ [A-Z][a-z]{2}", extra)
    return Order(state, oid, item, amount.removeprefix("Rs "), payment, date.group() if date else "")


def guard(answer: dict | None, message: str, order: Order) -> list[str]:
    """Reasons to stop an answer and send the chat to a person. Empty list: safe to send."""
    if not well_formed(answer):
        return ["answer is not valid"]
    why = []
    if answer["action"] != decide(answer["intent"], order.state):
        why.append("action breaks the store policy")
    if made_up_numbers(answer["reply"], message, order.facts()):
        why.append("reply has a date or amount that is not in the order")
    ids = order_ids(message)
    if ids and order.order_id and order.order_id not in ids:
        why.append("customer asked about an order that is not on this number")
    if not has_fact(answer["reply"], required_fact(answer["intent"], answer["action"], order)):
        why.append("reply leaves out the date the customer needs")
    return why
