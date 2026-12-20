"""The shared steps for lost and found reports: read the photo, save it, and look for matches."""

from datetime import datetime, timedelta, timezone
import logging
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

from app.db import build_blurred_public_url
from app.ml.embeddings import generate_image_embedding, generate_text_embedding, open_photo
from app.ml.matching import MAX_MATCHES, SHOW_FROM, get_location_metadata, score_match
from app.ml.privacy import hide_private_details
from app.ml.tagging import predict_category_and_color
from app.models import ItemResponse, MatchBreakdown, MatchResponse
from app.notifications import notify_user_by_id

logger = logging.getLogger("prapti-reports")

PHOTO_TYPES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
MAX_PHOTO_BYTES = 5 * 1024 * 1024
PAGE = 200
MAX_COMPARED = 2000

ITEM_FIELDS = "id, reporter_id, kind, status, description, category, color, location_id, event_time, blurred_image_path, created_at"
MATCH_FIELDS = ITEM_FIELDS + ", image_embedding, text_embedding"


def bad_request(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_400_BAD_REQUEST, detail=detail)


def to_item(row: Dict[str, Any], client: Any) -> ItemResponse:
    return ItemResponse(**{k: row.get(k) for k in ItemResponse.model_fields if k != "blurred_image_url"},
                        blurred_image_url=build_blurred_public_url(client.supabase_url, row.get("blurred_image_path")))


async def read_photo(photo: UploadFile) -> bytes:
    if photo.content_type not in PHOTO_TYPES:
        raise bad_request("Please use a JPG, PNG or WebP photo.")
    data = await photo.read()
    if not data:
        raise bad_request("This photo is empty.")
    if len(data) > MAX_PHOTO_BYTES:
        raise bad_request("This photo is larger than 5 MB.")
    try:
        open_photo(data)
    except Exception:
        raise bad_request("We can't open this photo. Please try another one.")
    return data


def parse_event_time(value: Optional[str]) -> datetime:
    now = datetime.now(timezone.utc)
    if not value:
        return now
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise bad_request("The date or time is not right.")
    parsed = parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    if parsed > now + timedelta(minutes=10):
        raise bad_request("The date can't be in the future.")
    return parsed


def save_report(client: Any, *, kind: str, user_id: str, location_id: str, description: Optional[str],
                event_time: Optional[str], photo: Optional[bytes], photo_type: Optional[str]) -> Dict[str, Any]:
    """Read the item with the model, hide private details, then save everything."""
    if location_id not in get_location_metadata():
        raise bad_request("Please choose a place on campus.")
    when = parse_event_time(event_time)
    description = (description or "").strip() or None

    photo_vector = generate_image_embedding(photo) if photo else None
    text_vector = generate_text_embedding(description)
    category, color = predict_category_and_color(photo_vector, text_vector, description)

    item_id = str(uuid4())
    original_path = blurred_path = None
    if photo:
        # If this fails, the report stops here. So an unsafe photo can never become public.
        safe_photo, _, _ = hide_private_details(photo, category)
        original_path = f"{item_id}/original.{PHOTO_TYPES[photo_type]}"
        blurred_path = f"{item_id}/blurred.jpg"
        client.storage.from_("originals").upload(path=original_path, file=photo, file_options={"content-type": photo_type})
        client.storage.from_("blurred").upload(path=blurred_path, file=safe_photo, file_options={"content-type": "image/jpeg"})

    row = {
        "id": item_id, "reporter_id": user_id, "kind": kind, "status": kind, "description": description,
        "category": category, "color": color, "location_id": location_id, "event_time": when.isoformat(),
        "original_image_path": original_path, "blurred_image_path": blurred_path,
        "image_embedding": photo_vector, "text_embedding": text_vector,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    client.table("items").insert(row).execute()
    return row


def open_items(client: Any, kind: str) -> List[Dict[str, Any]]:
    """Every open item of one kind, not only the newest ones."""
    rows: List[Dict[str, Any]] = []
    while len(rows) < MAX_COMPARED:
        page = (client.table("items").select(MATCH_FIELDS).eq("kind", kind).eq("status", kind)
                .order("created_at", desc=True).range(len(rows), len(rows) + PAGE - 1).execute().data or [])
        rows += page
        if len(page) < PAGE:
            break
    return rows


def find_matches(client: Any, lost: Dict[str, Any]) -> List[MatchResponse]:
    """The best found items for one lost report."""
    results = []
    for found in open_items(client, "found"):
        if found["reporter_id"] == lost["reporter_id"]:
            continue  # you don't need to claim your own report
        result = score_match(lost, found)
        if result and result.score >= SHOW_FROM:
            results.append(MatchResponse(
                found_item=to_item(found, client), score=result.score, strong=result.is_strong,
                breakdown=MatchBreakdown(visual=result.visual, text=result.text, location=result.location, time=result.time)))
    results.sort(key=lambda m: m.score, reverse=True)
    return results[:MAX_MATCHES]


def tell_owners(client: Any, found: Dict[str, Any]) -> int:
    """A new item was found. Send an alert to every owner with a strong match."""
    alerts = 0
    for lost in open_items(client, "lost"):
        if lost["reporter_id"] == found["reporter_id"]:
            continue
        result = score_match(lost, found)
        if result and result.is_strong:
            notify_user_by_id("match_found", lost["reporter_id"], {"category": lost.get("category"), "location_id": found["location_id"]}, client)
            alerts += 1
    return alerts
