"""The campus desk: every item, the numbers, and the original photo for a dispute."""

from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.auth import require_admin
from app.db import get_supabase_admin
from app.models import AdminStatsResponse, AdminStatusUpdateRequest, CategoryStats, ItemKind, ItemResponse, ItemStatus, LocationStats
from app.services.reports import ITEM_FIELDS, to_item

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/items", response_model=List[ItemResponse], summary="All items")
def list_items(
    status_filter: Optional[ItemStatus] = Query(None, alias="status"),
    location_id: Optional[str] = None,
    kind: Optional[ItemKind] = None,
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> List[ItemResponse]:
    client = get_supabase_admin()
    query = client.table("items").select(ITEM_FIELDS)
    for column, value in (("status", status_filter and status_filter.value), ("location_id", location_id), ("kind", kind and kind.value)):
        if value:
            query = query.eq(column, value)
    rows = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute().data or []
    return [to_item(row, client) for row in rows]


@router.post("/items/{item_id}/status", response_model=ItemResponse, summary="Change the status")
def change_status(item_id: UUID, payload: AdminStatusUpdateRequest) -> ItemResponse:
    client = get_supabase_admin()
    found = client.table("items").select(ITEM_FIELDS).eq("id", str(item_id)).maybe_single().execute()
    if not found or not found.data:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="We can't find this item.")
    old, new = found.data["status"], payload.status.value
    if new != old:
        # The database writes the change itself. With a reason, we add one more line.
        client.table("items").update({"status": new}).eq("id", str(item_id)).execute()
        if payload.note:
            client.table("status_history").insert({"item_id": str(item_id), "old_status": new, "new_status": new, "note": payload.note}).execute()
    return to_item({**found.data, "status": new}, client)


@router.get("/original/{item_id}", summary="The original photo, for 60 seconds")
def get_original(item_id: UUID) -> Dict[str, Any]:
    client = get_supabase_admin()
    found = client.table("items").select("original_image_path").eq("id", str(item_id)).maybe_single().execute()
    path = found.data.get("original_image_path") if found and found.data else None
    if not path:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="This report has no photo.")
    signed = client.storage.from_("originals").create_signed_url(path, 60)
    return {"item_id": str(item_id), "original_image_url": signed.get("signedURL") or signed.get("signedUrl"), "expires_in_seconds": 60}


@router.get("/stats", response_model=AdminStatsResponse, summary="The numbers")
def get_stats() -> AdminStatsResponse:
    client = get_supabase_admin()
    rows: List[Dict[str, Any]] = []
    while True:
        page = (client.table("items").select("kind, status, category, location_id").order("created_at", desc=True)
                .range(len(rows), len(rows) + 999).execute().data or [])
        rows += page
        if len(page) < 1000:
            break
    places: Dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        places[r["location_id"]][r["kind"]] += 1
    statuses = Counter(r["status"] for r in rows)
    lost = [r for r in rows if r["kind"] == "lost"]
    returned = sum(r["status"] == "returned" for r in lost)
    return AdminStatsResponse(
        by_status={s.value: statuses.get(s.value, 0) for s in ItemStatus},
        by_location=[LocationStats(location_id=k, lost=c["lost"], found=c["found"]) for k, c in sorted(places.items(), key=lambda x: -sum(x[1].values()))],
        by_category=[CategoryStats(category=k, count=n) for k, n in Counter(r["category"] for r in rows if r.get("category")).most_common()],
        return_rate=round(returned / len(lost), 2) if lost else 0.0,
    )
