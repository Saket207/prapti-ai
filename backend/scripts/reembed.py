"""
Run this once after you change the model.

The numbers (embeddings) in the database come from the old model, and two models can't be compared.
This script reads every photo and text again, and saves new numbers, item types and colours.

    cd backend
    python -m scripts.reembed            shows what it would do
    python -m scripts.reembed --save     saves the new numbers
"""

import sys

from app.db import get_supabase_admin
from app.ml.embeddings import generate_image_embedding, generate_text_embedding
from app.ml.tagging import predict_category_and_color


def main(save: bool) -> None:
    client = get_supabase_admin()
    done = failed = start = 0
    while True:
        rows = (client.table("items").select("id, description, original_image_path")
                .order("created_at").range(start, start + 99).execute().data or [])
        for row in rows:
            try:
                path = row["original_image_path"]
                photo = generate_image_embedding(client.storage.from_("originals").download(path)) if path else None
                text = generate_text_embedding(row["description"])
                category, color = predict_category_and_color(photo, text, row["description"])
                if save:
                    client.table("items").update({
                        "image_embedding": photo, "text_embedding": text, "category": category, "color": color,
                    }).eq("id", row["id"]).execute()
                done += 1
                print(f"{row['id']}  {category}, {color}")
            except Exception as exc:
                failed += 1
                print(f"{row['id']}  failed: {type(exc).__name__}")
        if len(rows) < 100:
            break
        start += 100
    print(f"{done} items {'saved' if save else 'checked, nothing saved'}. {failed} failed.")


if __name__ == "__main__":
    main("--save" in sys.argv)
