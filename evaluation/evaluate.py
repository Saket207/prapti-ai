"""
Test the matcher on items it did not learn from (5-fold cross-validation).
Run: python evaluation/evaluate.py

Every lost item is compared with all 116 found items. Place and time are not used here,
because we have no real history. So this test is about the item itself.
"""

import json

import numpy as np
from sklearn.model_selection import KFold

from common import CASES, HERE, PAIRS, apply, fit, load_vectors, similarities
from app.ml.matching import MAX_MATCHES, SHOW_FROM, STRONG_FROM
from app.ml.tagging import predict_category

vectors = load_vectors()
tables = similarities(vectors)
n = len(PAIRS)
report = {"items": n, "comparisons": n * n, "cases": {}}

for title in list(CASES)[:6]:
    names, scores = CASES[title], np.zeros((n, n))
    for train, test in KFold(5, shuffle=True, random_state=0).split(range(n)):
        model = fit(tables, names, train)
        for i in test:
            scores[i] = apply(model, tables, names, i)
    right = scores.diagonal()
    rank = (scores > right[:, None]).sum(1)
    others = scores.copy()
    np.fill_diagonal(others, 0)
    report["cases"][title] = {
        "right_item_first": round(float((rank < 1).mean()), 3),
        "right_item_in_top_3": round(float((rank < MAX_MATCHES).mean()), 3),
        "right_item_shown": round(float(((rank < MAX_MATCHES) & (right >= SHOW_FROM)).mean()), 3),
        "when_item_is_not_there_something_is_shown": round(float((others.max(1) >= SHOW_FROM).mean()), 3),
        "when_item_is_not_there_strong_alert": round(float((others.max(1) >= STRONG_FROM).mean()), 3),
    }

truth = [p["category"] for p in PAIRS]
right_type = lambda photo, text: round(float(np.mean([
    predict_category(vectors[photo][i] if photo else None, vectors[text][i] if text else None) == truth[i] for i in range(n)])), 3)
report["item_type"] = {"from_photo": right_type("found_photo", None), "from_words": right_type(None, "found_text"),
                       "from_both": right_type("found_photo", "found_text")}

(HERE / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
