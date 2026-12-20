"""Shared code for training and testing the matcher."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "backend"))

from app.ml.embeddings import embed_descriptions, embed_photos  # noqa: E402

PAIRS = json.loads((HERE / "pairs.json").read_text(encoding="utf-8"))
# What the owner gives + what the finder gives. The finder always adds a photo.
CASES = {
    "photo and words": ["ii", "ti", "it", "tt"],
    "words only": ["ti", "tt"],
    "photo only": ["ii", "it"],
    "photo and words, finder wrote nothing": ["ii", "ti"],
    "words only, finder wrote nothing": ["ti"],
    "photo only, finder wrote nothing": ["ii"],
    "words and words": ["tt"],
    "photo and finder's words": ["it"],
}


def load_vectors() -> dict:
    def photos(side):
        files = [Image.open(HERE / "photos" / f"{p['id']:03d}_{side}.webp").convert("RGB") for p in PAIRS]
        return np.concatenate([embed_photos(files[i:i + 32]) for i in range(0, len(files), 32)])

    return {"lost_photo": photos("lost"), "found_photo": photos("found"),
            "lost_text": embed_descriptions([p["lost"] for p in PAIRS]), "found_text": embed_descriptions([p["found"] for p in PAIRS])}


def similarities(v: dict) -> dict:
    """One table for each kind of comparison. Row = lost item, column = found item."""
    return {"ii": v["lost_photo"] @ v["found_photo"].T, "ti": v["lost_text"] @ v["found_photo"].T,
            "it": v["lost_photo"] @ v["found_text"].T, "tt": v["lost_text"] @ v["found_text"].T}


def fit(tables: dict, names: list, rows: np.ndarray) -> dict:
    """Learn the weights from some of the items."""
    from sklearn.linear_model import LogisticRegression

    grid = np.ix_(rows, rows)
    x = np.stack([tables[n][grid].ravel() for n in names], 1)
    y = np.eye(len(rows)).ravel()
    mean, std = x.mean(0), x.std(0)
    model = LogisticRegression().fit((x - mean) / std, y, sample_weight=np.where(y == 1, 30, 1))
    return {"mean": mean.tolist(), "std": std.tolist(), "weights": model.coef_[0].tolist(), "bias": float(model.intercept_[0])}


def apply(model: dict, tables: dict, names: list, row: int) -> np.ndarray:
    x = np.stack([tables[n][row] for n in names], 1)
    logit = ((x - model["mean"]) / model["std"]) @ np.array(model["weights"]) + model["bias"]
    return 1 / (1 + np.exp(-logit))
