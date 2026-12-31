"""Demo: try the tuned model next to the untrained one, and read every test answer."""

import json
import random
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hindesk.agent import respond  # noqa: E402
from hindesk.charts import CHECKS, NAMES, score_chart, training_chart  # noqa: E402
from hindesk.model import generate, load, parse  # noqa: E402
from hindesk.policy import random_order  # noqa: E402
from hindesk.prompts import messages  # noqa: E402
from hindesk.second import reader  # noqa: E402

st.set_page_config(page_title="Hinglish support model", page_icon="💬", layout="wide")

STATE_LABELS = {
    "SH": "Shipped, on the way", "PL": "Placed today", "OF": "Out for delivery", "DL": "Delayed",
    "DO": "Delivered, return window open", "DC": "Delivered, return window closed", "CA": "Cancelled, refund pending",
    "RD": "Returned, refund done", "NO": "No order on this number",
}
SAMPLES = {
    "Where is my parcel?": ("bhaiya parcel kahan tak pahucha mera", "SH"),
    "Wrong size": ("paise nahi chahiye wapas bas dusra size de do", "DO"),
    "Late return": ("ek mahina ho gaya lekin kabhi pehna nahi, return possible?", "DC"),
    "Cancel after shipping": ("ab iski zarurat nahi rahi, wapas mangwa lo raste se", "SH"),
    "Money cut, no order": ("paytm se paisa cut hua, order history khali hai", "NO"),
}


@st.cache_resource(show_spinner="Loading the 0.6B model (first time only)...")
def tuned():
    return load()


@st.cache_data
def results():
    return {p.stem.removeprefix("test_"): json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "results").glob("test_*.json")}


def run_model(chat, use_adapter=True):
    model, tok = tuned()
    if use_adapter:
        return generate(model, tok, [chat])[0]
    with model.disable_adapter():
        return generate(model, tok, [chat])[0]


def pick(name):
    st.session_state.message, st.session_state.state = SAMPLES[name]


def try_page():
    st.title("Hinglish customer support, answered by a 0.6B model")
    st.write("Type what a customer would send on WhatsApp. The model reads it with one line about their order, "
             "then picks the action and writes the reply.")
    st.session_state.setdefault("message", SAMPLES["Where is my parcel?"][0])
    st.session_state.setdefault("state", "SH")
    for col, name in zip(st.columns(len(SAMPLES)), SAMPLES):
        col.button(name, on_click=pick, args=(name,), width="stretch")
    left, right = st.columns([3, 2])
    message = left.text_input("Customer message", key="message", max_chars=300)
    state = right.selectbox("Order on this phone number", STATE_LABELS, format_func=STATE_LABELS.get, key="state")
    order = random_order(state, random.Random(11))
    st.caption(f"What the model sees about the order: `{order.facts()}`")
    compare = st.toggle("Also ask the same model without training", value=True)
    if not st.button("Get reply", type="primary") or not message.strip():
        return
    cols = st.columns(2 if compare else 1)
    with cols[0], st.container(border=True):
        st.subheader("After training")
        with st.spinner("Writing..."):
            r = respond(message, order, run_model, reader())
        st.chat_message("assistant").write(r.reply)
        if r.stopped:
            st.warning("Stopped by the safety check and sent to a person: " + "; ".join(r.stopped))
        else:
            st.markdown(f"**Request:** `{r.answer['intent']}`  \n**Action for the shop system:** `{r.action}`")
        with st.expander("Raw output"):
            st.code(r.raw, language="json")
    if compare:
        with cols[1], st.container(border=True):
            st.subheader("Before training")
            with st.spinner("Writing..."):
                raw = run_model(messages(message, order.facts()), use_adapter=False)
            st.code(raw or "(empty)", language="json", wrap_lines=True)
            if parse(raw) is None:
                st.caption("Not valid JSON, so a shop system could not use it.")


def results_page():
    st.title("Results on 209 messages the model never saw")
    st.write("Made-up customer messages, written one by one apart from the training phrases. The numbers below are the share of messages where "
             "the model picked the right action. Untrained models with a long prompt get the full rulebook and four examples.")
    data = results()
    shown = [k for k in NAMES if k in data]
    for col, k in zip(st.columns(len(shown)), shown):
        col.metric(NAMES[k], f"{data[k]['scores']['action']['value']:.0%}", help="Right action", border=True)
    safe = json.loads((ROOT / "results/safety.json").read_text())["test"]
    before, after = safe["safety check only"], safe["with second opinion"]
    st.info(f"**What reaches the customer.** With the safety check alone, {before['sent_with_wrong_action']} of the "
            f"{before['sent']} replies sent without a person carried a wrong action. With a second opinion from a small text "
            f"classifier it is {after['sent_with_wrong_action']} of {after['sent']}, and {after['to_a_person']} of 209 "
            "messages go to a person.")
    st.altair_chart(score_chart({k: data[k] for k in shown}), width="stretch")
    table = pd.DataFrame({NAMES[k]: {CHECKS[c]: f"{data[k]['scores'][c]['value']:.1%}" for c in CHECKS} for k in shown})
    st.dataframe(table, width="stretch")
    st.caption("Fully correct means every check passes. The 4B model loses most of its points on one habit: it copies the order ID "
               "from the order line even when the customer did not write one. Without that check it scores 74%, against 87% for "
               "the trained model.")


def answers_page():
    st.title("Read every test answer")
    data = results()
    keys = [k for k in NAMES if k in data]
    a, b = st.columns(2)
    name = a.selectbox("Model", keys, index=len(keys) - 1, format_func=NAMES.get)
    only = b.radio("Show", ["Mistakes", "Correct", "All"], horizontal=True)
    rows = [r for r in data[name]["rows"] if only == "All" or r["checks"]["fully_correct"] == (only == "Correct")]
    st.caption(f"{len(rows)} of {len(data[name]['rows'])} messages")
    for r in rows[:60]:
        with st.container(border=True):
            st.markdown(f"**{r['message']}**")
            st.caption(r["facts"])
            left, right = st.columns(2)
            left.markdown("Expected")
            left.json(r["expected"])
            right.markdown("Model")
            answer = parse(r["output"])
            if answer:
                right.json(answer)
            else:
                right.code(r["output"], wrap_lines=True)
            failed = [CHECKS[c] for c, ok in r["checks"].items() if not ok and c != "fully_correct"]
            if failed:
                st.markdown("Failed: " + ", ".join(failed))


def training_page():
    st.title("How it was trained")
    log = json.loads((ROOT / "adapter/training_log.json").read_text())
    c = st.columns(4)
    c[0].metric("Training messages", f"{log['train_rows']:,}", border=True)
    c[1].metric("Weights trained", f"{log['trainable_params'] / 596e6:.1%}", help="10.1M of 596M", border=True)
    c[2].metric("Time on 4 CPU cores", f"{log['minutes']:.0f} min", border=True)
    c[3].metric("GPU cost", "₹0", border=True)
    st.altair_chart(training_chart(log["history"]), width="stretch")
    st.caption("Loss: how surprised the model is by the right answer. Lower is better.")


st.navigation([
    st.Page(try_page, title="Try it", icon=":material/chat:", default=True),
    st.Page(results_page, title="Results", icon=":material/bar_chart:", url_path="results"),
    st.Page(answers_page, title="All test answers", icon=":material/list:", url_path="answers"),
    st.Page(training_page, title="Training", icon=":material/model_training:", url_path="training"),
]).run()
