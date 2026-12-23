"""Charts shared by the app."""

from __future__ import annotations

import altair as alt
import pandas as pd

# Fixed order and colour for every model, in all charts.
NAMES = {
    "base_short": "0.6B, untrained",
    "base_rulebook": "0.6B, long prompt",
    "qwen3_4b": "4B, long prompt",
    "tuned": "0.6B, trained",
}
COLOURS = {"base_short": "#9c9c9c", "base_rulebook": "#f47230", "qwen3_4b": "#00b894", "tuned": "#257de0"}
CHECKS = {
    "fully_correct": "Fully correct",
    "action": "Right action",
    "intent": "Right request type",
    "order_id": "Right order ID",
    "valid_json": "Usable JSON",
    "key_fact_in_reply": "Gives the key date",
    "no_made_up_numbers": "No made-up dates or amounts",
    "same_language": "Customer's language",
}


def score_chart(data: dict) -> alt.Chart:
    keys = [k for k in NAMES if k in data]
    rows = [{"Check": CHECKS[c], "Model": NAMES[k], "Share": data[k]["scores"][c]["value"]}
            for k in keys for c in ("fully_correct", "action", "intent", "valid_json", "same_language")]
    order = [NAMES[k] for k in keys]
    base = alt.Chart(pd.DataFrame(rows)).encode(
        y=alt.Y("Model:N", sort=order, title=None, axis=alt.Axis(ticks=False, domain=False, labelLimit=200)),
        x=alt.X("Share:Q", title=None, scale=alt.Scale(domain=[0, 1.12]), axis=None),
        tooltip=["Model", "Check", alt.Tooltip("Share:Q", format=".1%")],
    )
    bars = base.mark_bar(size=16, cornerRadiusEnd=4).encode(
        color=alt.Color("Model:N", scale=alt.Scale(domain=order, range=[COLOURS[k] for k in keys]), legend=None))
    labels = base.mark_text(align="left", dx=5).encode(text=alt.Text("Share:Q", format=".0%"))
    return alt.layer(bars, labels).properties(height=110, width=330).facet(
        facet=alt.Facet("Check:N", title=None, sort=[CHECKS[c] for c in CHECKS], header=alt.Header(labelFontSize=14, labelAnchor="start")),
        columns=2,
    )


def training_chart(history: list[dict]) -> alt.Chart:
    rows = [{"Step": h["step"], "Loss": h[key], "Data": label} for h in history
            for key, label in (("train_loss", "Training messages"), ("dev_loss", "Unseen dev messages")) if key in h]
    # The first dev value (before training) would flatten the rest of the curve.
    frame = pd.DataFrame([r for r in rows if r["Step"] > 0])
    return alt.Chart(frame).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=60)).encode(
        x=alt.X("Step:Q", title="Training step"), y=alt.Y("Loss:Q", title="Loss"),
        color=alt.Color("Data:N", title=None, legend=alt.Legend(orient="top"),
                        scale=alt.Scale(domain=["Training messages", "Unseen dev messages"], range=["#257de0", "#f47230"])),
        tooltip=["Data", "Step", alt.Tooltip("Loss:Q", format=".3f")],
    ).properties(height=340)
