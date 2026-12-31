"""A second opinion on what the customer wants, from a small text classifier that is not an LLM.

The safety check can see a wrong action or a made-up date, but not a misread request: the action then
fits what the model thought it read. The classifier learns from the same messages in a different way
and makes other mistakes, so when the two disagree a person should look.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from functools import cache
from pathlib import Path

TRAIN = Path(__file__).resolve().parent.parent / "data/train.jsonl"


def fit(texts: list[str], labels: list[str]):
    """Word and letter counts + logistic regression."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline, make_union

    counts = make_union(TfidfVectorizer(ngram_range=(1, 2)), TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)))
    return make_pipeline(counts, LogisticRegression(C=30, max_iter=2000)).fit(texts, labels)


@cache
def reader() -> Callable[[str], str]:
    """Trained on first use, which takes a few seconds. Nothing is stored, so no pickle has to be trusted."""
    rows = [json.loads(line) for line in open(TRAIN, encoding="utf-8")]
    model = fit([r["message"] for r in rows], [r["answer"]["intent"] for r in rows])
    return lambda message: str(model.predict([message])[0])
