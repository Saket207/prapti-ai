"""Learn the weights for the matcher and save them for the app. Run: python evaluation/train_matcher.py"""

import json

import numpy as np

from common import CASES, HERE, PAIRS, fit, load_vectors, similarities

tables = similarities(load_vectors())
rows = np.arange(len(PAIRS))
rounded = lambda m: {k: [round(x, 5) for x in v] if isinstance(v, list) else round(v, 5) for k, v in m.items()}
models = {"+".join(names): rounded(fit(tables, names, rows)) for names in CASES.values()}
target = HERE.parent / "backend" / "app" / "ml" / "matcher_weights.json"
target.write_text(json.dumps({"trained_on": len(PAIRS), "models": models}, indent=2) + "\n", encoding="utf-8")
print("Saved", target)
