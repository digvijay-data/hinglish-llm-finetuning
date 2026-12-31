import json
import random
from pathlib import Path

import pytest

from hindesk.agent import FALLBACK, respond
from hindesk.check import guard, has_fact, made_up_numbers, parse_facts, score
from hindesk.model import parse
from hindesk.policy import ACTIONS, INTENTS, STATES, Order, decide, random_order
from hindesk.text import language, order_ids

DATA = Path(__file__).resolve().parent.parent / "data"
SHIPPED = Order("SH", "OD12345", "Silk Saree", "1299", "UPI", "13 Dec")
GOOD = {"intent": "order_status", "order_id": None, "action": "share_status", "reply": "Aapka Silk Saree 13 Dec tak pahunch jayega."}


def load(split):
    return [json.loads(x) for x in open(DATA / f"{split}.jsonl", encoding="utf-8")]


def test_policy_covers_every_request_and_state():
    assert {decide(i, s) for i in INTENTS for s in STATES} == set(ACTIONS)


@pytest.mark.parametrize("intent,state,action", [
    ("cancel_order", "PL", "cancel_order"), ("cancel_order", "SH", "refuse_at_door"), ("return_request", "DC", "deny_policy"),
    ("order_status", "DO", "handover"), ("refund_status", "RD", "share_refund"), ("address_change", "OF", "deny_policy"),
    ("invoice_request", "NO", "ask_order_id"), ("other", "NO", "none"),
])
def test_policy_examples(intent, state, action):
    assert decide(intent, state) == action


@pytest.mark.parametrize("state", STATES)
def test_order_line_reads_back(state):
    order = random_order(state, random.Random(1))
    back = parse_facts(order.facts(), state)
    assert back.order_id == order.order_id
    if state not in ("NO", "OF", "DL"):
        assert back == order


@pytest.mark.parametrize("split", ["train", "dev", "test"])
def test_every_label_passes_its_own_checks(split):
    for row in load(split):
        assert score(row["answer"], row)["fully_correct"], row
        assert guard(row["answer"], row["message"], parse_facts(row["facts"], row["state"])) == [], row


def test_no_dev_or_test_message_in_training():
    train = {r["message"].lower() for r in load("train")}
    for split in ("dev", "test"):
        long = [r["message"].lower() for r in load(split) if len(r["message"].split()) > 2]
        assert not train & set(long)


def test_language():
    assert language("mera order kab aayega") == "hi"
    assert language("where is my order") == "en"
    assert language("मेरा ऑर्डर कहाँ है") == "deva"
    assert order_ids("od12345 aur OD54321") == ["OD12345", "OD54321"]


def test_made_up_numbers_and_dates():
    facts = SHIPPED.facts()
    assert made_up_numbers("13 Dec tak aayega", "kab aayega", facts) == set()
    assert made_up_numbers("15 Dec tak aayega", "kab aayega", facts) == {"15"}
    assert has_fact("It arrives December 13", ("13 Dec",)) and not has_fact("jaldi aayega", ("13 Dec",))


def test_parse_accepts_fences_and_rejects_noise():
    assert parse('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse("sorry") is None and parse('{"a": ') is None and parse("") is None


def test_good_answer_is_sent():
    r = respond("kab aayega", SHIPPED, lambda chat: json.dumps(GOOD))
    assert r.reply == GOOD["reply"] and not r.stopped


@pytest.mark.parametrize("message,change,reason", [
    ("kab aayega", {"action": "cancel_order"}, "policy"),
    ("kab aayega", {"reply": "15 Dec tak aa jayega"}, "not in the order"),
    ("kab aayega", {"reply": "Jaldi aa jayega"}, "leaves out"),
    ("OD99999 kab aayega", {}, "not on this number"),
    ("kab aayega", {"intent": "refund_lelo"}, "not valid"),
])
def test_guard_hands_bad_answers_to_a_person(message, change, reason):
    r = respond(message, SHIPPED, lambda chat: json.dumps(GOOD | change))
    assert r.action == "handover" and r.reply == FALLBACK["hi"] and reason in "; ".join(r.stopped)


def test_a_second_opinion_stops_a_misread_request():
    """The answer is perfectly safe for an order_status question. The customer asked for something else."""
    run = lambda chat: json.dumps(GOOD)  # noqa: E731
    assert not respond("kab aayega", SHIPPED, run, lambda m: "order_status").stopped
    r = respond("ye order rok do", SHIPPED, run, lambda m: "cancel_order")
    assert r.action == "handover" and "cancel_order" in r.stopped[0]


def test_the_classifier_reads_simple_requests():
    pytest.importorskip("sklearn")
    from hindesk.second import reader

    assert reader()("mera order kab aayega") == "order_status"
    assert reader()("order cancel kar do") == "cancel_order"


def test_published_safety_numbers_repeat():
    pytest.importorskip("sklearn")
    from scripts.safety import measure

    assert measure("test") == json.loads((DATA.parent / "results/safety.json").read_text())["test"]
