"""Store policy: what should happen for each request, given the state of the order.

This is the single source of truth. Training labels, test labels and the guard all read it.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

INTENTS = (
    "order_status", "cancel_order", "return_request", "exchange_request", "refund_status", "payment_issue",
    "damaged_or_wrong", "address_change", "invoice_request", "human_request", "other",
)
ACTIONS = (
    "share_status", "cancel_order", "refuse_at_door", "start_return", "start_exchange", "share_refund",
    "update_address", "send_invoice", "deny_policy", "ask_order_id", "handover", "none",
)
# Numbers a reply may use without finding them in the order: 7-day return window, 24-hour call back.
POLICY_NUMBERS = {"7", "24"}

STATES = {
    "PL": "placed", "PK": "packed", "SH": "shipped", "OF": "out for delivery", "DL": "delayed",
    "DO": "delivered", "DC": "delivered", "CA": "cancelled", "CD": "cancelled", "RP": "returned",
    "RD": "returned", "NO": "not found",
}
NOT_DELIVERED = ("PL", "PK", "SH", "OF", "DL")
CLOSED = ("CA", "CD", "RP", "RD")

ITEMS = (
    "Cotton Kurta", "Running Shoes", "Silk Saree", "Denim Jeans", "Wrist Watch", "Bluetooth Earphones",
    "Steel Bottle", "Leather Wallet", "Printed Bedsheet", "Kids T-Shirt", "Kolhapuri Chappal", "Phone Charger",
    "Backpack", "Winter Jacket", "Formal Shirt", "Handbag",
)
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


@dataclass(frozen=True)
class Order:
    state: str
    order_id: str = ""
    item: str = ""
    amount: str = ""
    payment: str = ""
    date: str = ""  # ETA, return deadline or refund date, depending on the state

    @property
    def status(self) -> str:
        return STATES[self.state]

    def facts(self) -> str:
        """The one line about the order that the backend adds to the prompt."""
        if self.state == "NO":
            return "order: not found"
        extra = {
            "PL": f"eta: {self.date}", "PK": f"eta: {self.date}", "SH": f"eta: {self.date}", "OF": "eta: today",
            "DL": "eta: not confirmed", "DO": f"return window: open till {self.date}",
            "DC": f"return window: closed on {self.date}", "CA": f"refund: processing, by {self.date}",
            "CD": f"refund: done on {self.date}", "RP": f"refund: processing, by {self.date}",
            "RD": f"refund: done on {self.date}",
        }[self.state]
        return (f"order: {self.order_id} | {self.item} | Rs {self.amount} | {self.payment} | "
                f"status: {self.status} | {extra}")


def random_order(state: str, rng: random.Random, order_id: str | None = None, item: str = "") -> Order:
    if state == "NO":
        return Order("NO")
    pay = ("UPI", "Card") if state in ("CA", "CD") else ("UPI", "Card", "COD")
    return Order(
        state, order_id or f"OD{rng.randint(10000, 99999)}", item or rng.choice(ITEMS), str(rng.randint(19, 399) * 10 + 9),
        rng.choice(pay), f"{rng.randint(1, 28)} {rng.choice(MONTHS)}",
    )


def decide(intent: str, state: str) -> str:
    """Policy table: request + order state -> the action the shop should take."""
    if intent == "other":
        return "none"
    if intent in ("human_request", "payment_issue", "damaged_or_wrong"):
        return "handover"
    if state == "NO":
        return "ask_order_id"
    if intent == "invoice_request":
        return "send_invoice"
    if intent == "order_status":
        # Delayed, or marked delivered while the customer is still asking for it: a person must look.
        return "handover" if state in ("DL", "DO", "DC") else "share_status"
    if intent == "cancel_order":
        if state in ("PL", "PK"):
            return "cancel_order"
        if state in ("SH", "OF", "DL"):
            return "refuse_at_door"
        return {"DO": "start_return", "DC": "deny_policy"}.get(state, "share_status")
    if intent in ("return_request", "exchange_request"):
        if state == "DO":
            return "start_return" if intent == "return_request" else "start_exchange"
        if state == "DC":
            return "deny_policy"
        return "share_status" if state in NOT_DELIVERED else "share_refund"
    if intent == "refund_status":
        return "share_refund" if state in CLOSED else "handover"
    if intent == "address_change":
        return "update_address" if state in ("PL", "PK") else "deny_policy"
    raise ValueError(f"unknown intent: {intent}")


def required_fact(intent: str, action: str, order: Order) -> tuple[str, ...]:
    """Words of which at least one must be in the reply, or () when nothing is required."""
    if action in ("share_status", "share_refund", "start_return", "start_exchange") or (
        action == "deny_policy" and intent != "address_change"
    ):
        if order.state == "OF":
            return ("aaj", "today")
        if order.state == "DL":
            return ("late", "delay", "delayed", "deri")
        return (order.date,)
    if action == "ask_order_id":
        return ("order id", "order number")
    return ()
