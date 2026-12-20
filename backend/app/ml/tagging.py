"""Item type and colour. The photo and the words are both used when we have them."""

import re
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from app.ml.embeddings import embed_texts, to_vector

CATEGORY_WORDS: Dict[str, List[str]] = {
    "wallet": ["wallet", "purse", "card holder", "clutch wallet"],
    "phone": ["mobile phone", "smartphone"],
    "keys": ["bunch of keys", "key with a keychain"],
    "bag": ["backpack", "handbag", "tote bag", "laptop sleeve", "laptop bag"],
    "bottle": ["water bottle", "steel flask", "shaker bottle"],
    "earphones": ["headphones", "earbuds in a case", "neckband earphones"],
    "id_card": ["student ID card", "identity card with a photo", "bank card"],
    "glasses": ["sunglasses", "eyeglasses"],
    "notebook": ["notebook", "diary", "textbook"],
    "umbrella": ["umbrella", "folded umbrella"],
    "watch": ["wrist watch", "smartwatch"],
    "charger": ["phone charger", "charging cable", "power bank"],
    "calculator": ["scientific calculator"],
    "clothing": ["cap", "hat", "jacket", "hoodie", "shirt"],
    "stationery": ["pen", "pencil", "scissors", "pencil box"],
    "electronics": ["computer mouse", "keyboard", "speaker", "USB pen drive"],
}
CATEGORIES = list(CATEGORY_WORDS)
COLORS = ["black", "white", "grey", "silver", "brown", "beige", "red", "maroon", "orange", "yellow",
          "gold", "green", "blue", "navy", "purple", "pink"]
_PROMPTS = ["a photo of a {}.", "a lost {} on the floor.", "a photo of a {} on a table."]


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


@lru_cache(maxsize=1)
def _category_vectors() -> List[np.ndarray]:
    return [
        _unit(embed_texts([p.format(w) for w in words for p in _PROMPTS]).reshape(len(words), len(_PROMPTS), -1).mean(1))
        for words in CATEGORY_WORDS.values()
    ]


@lru_cache(maxsize=32)
def _color_vectors(category: str) -> np.ndarray:
    word = CATEGORY_WORDS.get(category, ["object"])[0]
    return embed_texts([f"a photo of a {c} {word}." for c in COLORS])


def predict_category(photo_vector: Any = None, text_vector: Any = None) -> Optional[str]:
    """Add the evidence from the photo and from the words, then take the best type."""
    total = np.zeros(len(CATEGORIES))
    for vector in (to_vector(photo_vector), to_vector(text_vector)):
        if vector is None:
            continue
        scores = np.array([float((v @ vector).max()) for v in _category_vectors()])
        total += (scores - scores.mean()) / scores.std()
    return CATEGORIES[int(total.argmax())] if total.any() else None


def color_from_text(text: Optional[str]) -> Optional[str]:
    words = re.findall(r"[a-z]+", (text or "").lower().replace("gray", "grey"))
    return next((w for w in words if w in COLORS), None)


def predict_color(photo_vector: Any, category: Optional[str], text: Optional[str] = None) -> Optional[str]:
    """A colour that a person wrote is more reliable than a guess from the photo."""
    written = color_from_text(text)
    vector = to_vector(photo_vector)
    if written or vector is None:
        return written
    return COLORS[int((_color_vectors(category or "") @ vector).argmax())]


def predict_category_and_color(photo_vector: Any, text_vector: Any, text: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    category = predict_category(photo_vector, text_vector)
    return category, predict_color(photo_vector, category, text)
