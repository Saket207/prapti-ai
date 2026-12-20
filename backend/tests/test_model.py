"""The matching rules, the privacy step and the emails."""

from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pytest

from app.ml import privacy
from app.ml.embeddings import generate_image_embedding, generate_text_embedding
from app.ml.matching import score_match
from app.ml.tagging import predict_category_and_color
from app.notifications import notify, notify_user_by_id
from app.notifications.notify import MESSAGES, _html
from app.routes.claims import read_code, simple_answer
from conftest import PHOTOS

ROOT = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)


def item(words=None, picture=None, place="block_2_library", hours=0):
    return {
        "text_embedding": generate_text_embedding(words) if words else None,
        "image_embedding": generate_image_embedding((PHOTOS / picture).read_bytes()) if picture else None,
        "location_id": place, "event_time": (NOW + timedelta(hours=hours)).isoformat(),
        "description": words, "category": None, "color": None,
    }


def test_right_item_wins():
    lost = item("blue backpack", "020_lost.webp")
    right = score_match(lost, item("blue laptop bag with straps", "020_found.webp", hours=2)).score
    wrong = score_match(lost, item("black umbrella", "072_found.webp", hours=2)).score
    assert right > 0.9 and wrong < 0.2


def test_place_and_time_help():
    lost = item("blue backpack", "020_lost.webp")
    near = score_match(lost, item(None, "020_found.webp", hours=2)).score
    far = score_match(lost, item(None, "020_found.webp", place="parking_bays", hours=2)).score
    too_early = score_match(lost, item(None, "020_found.webp", hours=-72)).score
    assert near > far > too_early


@pytest.mark.parametrize("words, category, color", [
    ("my black leather wallet", "wallet", "black"),
    ("student ID card with blue lanyard", "id_card", "blue"),
    ("I left my silver keys open on the bench", "keys", "silver"),
])
def test_item_type_from_words(words, category, color):
    assert predict_category_and_color(None, generate_text_embedding(words), words) == (category, color)


def _card():
    picture = Image.new("RGB", (900, 560), "white")
    draw = ImageDraw.Draw(picture)
    font = ImageFont.load_default(size=46)
    for n, line in enumerate(["SAMPLE STUDENT", "USN 1XX00XX000", "Phone 00000 00000"]):
        draw.text((60, 140 + n * 110), line, fill="black", font=font)
    data = io.BytesIO()
    picture.save(data, "PNG")
    return data.getvalue()


def test_card_text_is_hidden():
    safe, _, lines = privacy.hide_private_details(_card(), "id_card")
    assert lines >= 3
    image = cv2.imdecode(np.frombuffer(safe, np.uint8), cv2.IMREAD_GRAYSCALE)
    assert image[130:430].min() > 60  # the black letters are gone


def test_barcode_on_a_card_is_found():
    card = cv2.imread(str(ROOT / "frontend/public/privacy/before.webp"))
    assert privacy.find_codes(card)


def test_a_normal_photo_stays_the_same():
    _, faces, lines = privacy.hide_private_details((PHOTOS / "020_found.webp").read_bytes(), "bag")
    assert (faces, lines) == (0, 0)


def test_a_privacy_error_stops_the_report(monkeypatch):
    def broken(_):
        raise RuntimeError("no model")
    monkeypatch.setattr(privacy, "find_faces", broken)
    with pytest.raises(RuntimeError):
        privacy.hide_private_details(_card(), "id_card")


def test_answers_and_codes():
    assert simple_answer("It is a Red  Keychain!") == simple_answer("red keychain")
    assert simple_answer("red") != simple_answer("blue")
    assert read_code(" abcd 2345 ") == "ABCD-2345"


def test_emails():
    for message in MESSAGES.values():
        page = _html(message, "<b>Sam</b>", "wallet", "Library", "http://localhost:3000/items")
        assert "&lt;b&gt;Sam" in page and "{item}" not in page
    assert notify("match_found", {"email": "sam@example.com"}, {"category": "wallet"}) is False  # demo mode sends nothing
    assert notify("unknown", {"email": "sam@example.com"}, {}) is False
    assert notify_user_by_id("returned", "nobody", {}, None) is False  # an error never reaches the user


def test_frontend_has_the_same_places():
    read = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
    assert read("shared/campus_locations.json") == read("frontend/src/data/campus_locations.json")
