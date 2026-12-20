"""
Writes the numbers and examples that the website shows. Everything comes from the real model.

    python evaluation/export_showcase.py
"""

import json
import os
from pathlib import Path
import sys
import time

os.environ["DEMO_MODE"] = "true"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.db import get_supabase_admin  # noqa: E402
from app.demo.seed import fill_demo  # noqa: E402
from app.ml.embeddings import generate_image_embedding, generate_text_embedding  # noqa: E402
from app.ml.matching import score_match  # noqa: E402
from app.ml.tagging import predict_category_and_color  # noqa: E402
from app.services.reports import open_items  # noqa: E402

PHOTOS = ROOT / "evaluation" / "photos"
# id, the owner's photo in the test set, the picture on the website, the owner's words, the place
OWNERS = [
    ("backpack", "020_lost.webp", "blue backpack, I use it for my laptop", "block_2_library"),
    ("headphones", "034_lost.webp", "black headphones with orange circles", "block_19_computing_hub"),
    ("watch-front", "189_lost.webp", "watch with brown leather strap, white dial", "indoor_gym_sports"),
    ("cap", "170_lost.webp", "navy blue cap", "parking_bays"),
    ("bottle", "085_lost.webp", "glass bottle with pink cover", "indoor_gym_sports"),
]


def main() -> None:
    fill_demo()
    samples = {s["words"]: s["photo"].removesuffix(".webp") for s in json.loads((ROOT / "backend/app/demo/samples.json").read_text(encoding="utf-8")) if s["photo"]}
    found = open_items(get_supabase_admin(), "found")
    out = []
    for name, photo, words, place in OWNERS:
        start = time.perf_counter()
        picture, text = generate_image_embedding((PHOTOS / photo).read_bytes()), generate_text_embedding(words)
        category, color = predict_category_and_color(picture, text, words)
        first = min((f for f in found), key=lambda f: -score_match({"image_embedding": picture, "text_embedding": text, "location_id": place, "event_time": f["event_time"]}, f).score)
        lost = {"image_embedding": picture, "text_embedding": text, "location_id": place, "event_time": first["event_time"]}
        ranked = sorted(((score_match(lost, f), f) for f in found), key=lambda x: -x[0].score)
        out.append({
            "id": name, "words": words, "place": place, "category": category, "color": color,
            "seconds": round(time.perf_counter() - start, 2), "compared": len(found),
            "top": [{"picture": samples[f["description"]], "words": f["description"], "place": f["location_id"],
                     "score": round(m.score, 3), "visual": round(m.visual, 2), "text": round(m.text, 2), "strong": m.is_strong}
                    for m, f in ranked[:3]],
        })
    target = ROOT / "frontend/src/data/showcase.json"
    target.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for o in out:
        print(o["id"], o["category"], o["color"], o["seconds"], [(t["picture"], t["score"]) for t in o["top"]])


if __name__ == "__main__":
    main()
