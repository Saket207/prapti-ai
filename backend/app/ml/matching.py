"""
How strong is the match between one lost report and one found item?

1. Compare every pair that exists: photo-photo, words-photo, photo-words, words-words.
2. Turn them into one number with the learned weights in matcher_weights.json
   (made by evaluation/train_matcher.py).
3. Add a little evidence for the place and the time. These are simple rules, not learned,
   because we have no real history yet.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.ml.embeddings import to_vector

WEIGHTS_FILE = Path(__file__).with_name("matcher_weights.json")
LOCATIONS_FILE = Path(__file__).resolve().parents[3] / "shared" / "campus_locations.json"

SHOW_FROM = 0.50  # weaker matches are not shown
STRONG_FROM = 0.97  # strong matches also send an alert
MAX_MATCHES = 3


@dataclass
class MatchScore:
    score: float
    visual: float
    text: float
    location: float
    time: float

    @property
    def is_strong(self) -> bool:
        return self.score >= STRONG_FROM


@lru_cache(maxsize=1)
def get_weights() -> Dict[str, Any]:
    return json.loads(WEIGHTS_FILE.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def get_location_metadata() -> Dict[str, Dict[str, Any]]:
    return {row["id"]: row for row in json.loads(LOCATIONS_FILE.read_text(encoding="utf-8"))}


def _sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, x))))


def parse_time(value: Any) -> Optional[datetime]:
    if value is None:
        return None
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def location_evidence(lost_at: Optional[str], found_at: Optional[str]) -> float:
    if not lost_at or not found_at:
        return 0.0
    if lost_at == found_at:
        return 1.0
    places = get_location_metadata()
    a, b = places.get(lost_at), places.get(found_at)
    if a and b and a.get("sector") == b.get("sector"):
        return 0.3
    return -0.5


def time_evidence(lost_time: Any, found_time: Any) -> float:
    lost, found = parse_time(lost_time), parse_time(found_time)
    if lost is None or found is None:
        return 0.0
    hours = (found - lost).total_seconds() / 3600
    if hours < -24:
        return -4.0  # it was found at least a day before it was lost
    if hours <= 72:
        return 0.5
    if hours <= 24 * 14:
        return 0.0
    return -0.7


def _pairs(lost: Dict[str, Any], found: Dict[str, Any]) -> Dict[str, float]:
    lost_photo, lost_text = to_vector(lost.get("image_embedding")), to_vector(lost.get("text_embedding"))
    found_photo, found_text = to_vector(found.get("image_embedding")), to_vector(found.get("text_embedding"))
    sides = {"ii": (lost_photo, found_photo), "ti": (lost_text, found_photo),
             "it": (lost_photo, found_text), "tt": (lost_text, found_text)}
    return {name: float(a @ b) for name, (a, b) in sides.items() if a is not None and b is not None}


def item_logit(pairs: Dict[str, float]) -> Optional[float]:
    if not pairs:
        return None
    model = get_weights()["models"]["+".join(pairs)]
    return model["bias"] + sum(w * (pairs[k] - m) / s for k, w, m, s in
                               zip(pairs, model["weights"], model["mean"], model["std"]))


def _part(pairs: Dict[str, float], names: List[str]) -> float:
    """A 0 to 1 value for one part, so that people can see where a match comes from."""
    values = []
    for name in names:
        if name in pairs:
            model = get_weights()["models"][name]
            values.append(_sigmoid(model["bias"] + model["weights"][0] * (pairs[name] - model["mean"][0]) / model["std"][0]))
    return round(max(values), 2) if values else 0.0


def score_match(lost: Dict[str, Any], found: Dict[str, Any]) -> Optional[MatchScore]:
    """Score one lost report against one found item. Returns None when there is nothing to compare."""
    pairs = _pairs(lost, found)
    logit = item_logit(pairs)
    if logit is None:
        return None
    place = location_evidence(lost.get("location_id"), found.get("location_id"))
    when = time_evidence(lost.get("event_time"), found.get("event_time"))
    return MatchScore(
        score=round(_sigmoid(logit + place + when), 2),
        visual=_part(pairs, ["ii", "ti"]),
        text=_part(pairs, ["tt", "it"]),
        location={1.0: 1.0, 0.3: 0.6, 0.0: 0.5}.get(place, 0.2),
        time={0.5: 1.0, 0.0: 0.6, -0.7: 0.3}.get(when, 0.0),
    )
