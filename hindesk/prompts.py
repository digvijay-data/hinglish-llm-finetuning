"""Prompts. The tuned model gets the short one; untuned models get the full rulebook and examples."""

from __future__ import annotations

import json

SHORT = (
    "You are the support assistant of an Indian online store. Read the customer message and the order line, "
    "then answer with JSON only: intent, order_id, action, reply."
)

RULEBOOK = """You are the support assistant of an Indian online store. Read the customer message and the order line, then answer with one JSON object and nothing else.

Keys:
- "intent": one of order_status, cancel_order, return_request, exchange_request, refund_status, payment_issue, damaged_or_wrong, address_change, invoice_request, human_request, other
- "order_id": the order ID written in the customer message (like OD12345), or null if the message has none. Do not copy it from the order line.
- "action": one of share_status, cancel_order, refuse_at_door, start_return, start_exchange, share_refund, update_address, send_invoice, deny_policy, ask_order_id, handover, none
- "reply": 1 or 2 short sentences in the customer's own language. If they write Hinglish, reply in Hinglish using Roman letters.

How to choose the action, first rule that fits:
1. intent other (greetings, thanks, general questions): none
2. intent human_request, payment_issue or damaged_or_wrong: handover
3. order line says "not found": ask_order_id
4. invoice_request: send_invoice
5. order_status: handover if the order is delayed or delivered (the customer did not get it), otherwise share_status
6. cancel_order: placed or packed: cancel_order. shipped, out for delivery or delayed: refuse_at_door. delivered: start_return if the return window is open, deny_policy if closed. Already cancelled or returned: share_status
7. return_request / exchange_request: delivered with open window: start_return / start_exchange. delivered with closed window: deny_policy. not delivered yet: share_status. Cancelled or returned: share_refund
8. refund_status: cancelled or returned: share_refund. Otherwise handover
9. address_change: placed or packed: update_address. Otherwise deny_policy

Reply rules: use only dates and amounts from the order line. Always give the date that matters (ETA, return deadline or refund date). For handover say the team will reply within 24 hours. Returns are possible for 7 days after delivery."""

EXAMPLES = [
    ("mera order kahan hai", "order: OD55120 | Backpack | Rs 1299 | UPI | status: shipped | eta: 14 Mar",
     {"intent": "order_status", "order_id": None, "action": "share_status",
      "reply": "Aapka Backpack raste me hai aur 14 Mar tak pahunch jayega."}),
    ("OD40718 return karna hai", "order: OD40718 | Silk Saree | Rs 2499 | COD | status: delivered | return window: closed on 3 Jun",
     {"intent": "return_request", "order_id": "OD40718", "action": "deny_policy",
      "reply": "Maaf kijiye, Silk Saree ki return window 3 Jun ko band ho chuki hai, isliye ab ye nahi ho payega."}),
    ("tuta hua product mila", "order: OD73391 | Wrist Watch | Rs 1899 | Card | status: delivered | return window: open till 9 Aug",
     {"intent": "damaged_or_wrong", "order_id": None, "action": "handover",
      "reply": "Maaf kijiye, aisa nahi hona chahiye tha. Product ki photo bhej dijiye, team 24 ghante me solution degi."}),
    ("I want to cancel my order", "order: not found",
     {"intent": "cancel_order", "order_id": None, "action": "ask_order_id",
      "reply": "I could not find an order on this number. Please send your order ID."}),
]


def user_turn(message: str, facts: str) -> str:
    return f"message: {message}\n{facts}"


def messages(message: str, facts: str, style: str = "short") -> list[dict]:
    """style: 'short' (tuned model) or 'rulebook' (untuned models: full policy + 4 examples)."""
    if style == "short":
        return [{"role": "system", "content": SHORT}, {"role": "user", "content": user_turn(message, facts)}]
    chat = [{"role": "system", "content": RULEBOOK}]
    for msg, order, answer in EXAMPLES:
        chat += [{"role": "user", "content": user_turn(msg, order)},
                 {"role": "assistant", "content": json.dumps(answer)}]
    return [*chat, {"role": "user", "content": user_turn(message, facts)}]
