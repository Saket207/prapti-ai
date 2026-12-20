"""Fills the demo with sample reports. They go through the same steps as a real report."""

from datetime import datetime, timedelta, timezone
import json
import logging
from pathlib import Path

from app.db import get_supabase_admin
from app.demo.store import DEMO_PEOPLE, reset
from app.services.reports import save_report

logger = logging.getLogger("prapti-demo")
HERE = Path(__file__).parent


def fill_demo() -> None:
    reset()
    client = get_supabase_admin()
    now = datetime.now(timezone.utc)
    samples = json.loads((HERE / "samples.json").read_text(encoding="utf-8"))
    for s in samples:
        photo = (HERE / "photos" / s["photo"]).read_bytes() if s.get("photo") else None
        when = (now - timedelta(hours=s["hours_ago"])).isoformat()
        row = save_report(client, kind=s["kind"], user_id=DEMO_PEOPLE[s["by"]]["id"], location_id=s["place"],
                          description=s["words"], event_time=when, photo=photo, photo_type="image/webp" if photo else None)
        client.table("items").update({"created_at": when}).eq("id", row["id"]).execute()
        if s["kind"] == "found":
            client.table("item_secrets").insert({"item_id": row["id"], "question": s["question"], "answer": s["answer"]}).execute()
        if s.get("status"):
            client.table("items").update({"status": s["status"]}).eq("id", row["id"]).execute()
    logger.info("Demo ready with %d sample reports.", len(samples))
