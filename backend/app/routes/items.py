"""Report a lost or a found item, and see your own reports."""

from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool

from app.auth import get_current_user
from app.db import get_supabase_admin
from app.models import ItemResponse, LostItemCreatedResponse
from app.services.reports import ITEM_FIELDS, bad_request, find_matches, read_photo, save_report, tell_owners, to_item

router = APIRouter()


@router.post("/found", response_model=ItemResponse, status_code=status.HTTP_201_CREATED, summary="Report a found item")
async def report_found_item(
    background: BackgroundTasks,
    photo: UploadFile = File(...),
    location_id: str = Form(...),
    secret_question: str = Form(..., min_length=3, max_length=200),
    secret_answer: str = Form(..., min_length=1, max_length=200),
    description: Optional[str] = Form(None, max_length=600),
    event_time: Optional[str] = Form(None),
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> ItemResponse:
    if not secret_question.strip() or not secret_answer.strip():
        raise bad_request("Please write a question and its answer.")
    data = await read_photo(photo)
    client = get_supabase_admin()
    row = await run_in_threadpool(
        save_report, client, kind="found", user_id=current_user["id"], location_id=location_id,
        description=description, event_time=event_time, photo=data, photo_type=photo.content_type)
    try:
        client.table("item_secrets").insert(
            {"item_id": row["id"], "question": secret_question.strip(), "answer": secret_answer.strip()}).execute()
    except Exception:
        # An item without a question can never be claimed, so we remove it.
        client.table("items").delete().eq("id", row["id"]).execute()
        raise
    background.add_task(tell_owners, client, row)
    return to_item(row, client)


@router.post("/lost", response_model=LostItemCreatedResponse, status_code=status.HTTP_201_CREATED, summary="Report a lost item")
async def report_lost_item(
    location_id: str = Form(...),
    photo: Optional[UploadFile] = File(None),
    description: Optional[str] = Form(None, max_length=600),
    event_time: Optional[str] = Form(None),
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> LostItemCreatedResponse:
    has_photo = bool(photo and photo.filename)
    if not has_photo and not (description and description.strip()):
        raise bad_request("Please add a photo or write a few words.")
    data = await read_photo(photo) if has_photo else None
    client = get_supabase_admin()
    row = await run_in_threadpool(
        save_report, client, kind="lost", user_id=current_user["id"], location_id=location_id,
        description=description, event_time=event_time, photo=data, photo_type=photo.content_type if has_photo else None)
    return LostItemCreatedResponse(item=to_item(row, client), matches=await run_in_threadpool(find_matches, client, row))


@router.get("/mine", response_model=List[ItemResponse], summary="My reports")
def get_my_items(current_user: Dict[str, Any] = Depends(get_current_user)) -> List[ItemResponse]:
    client = get_supabase_admin()
    rows = (client.table("items").select(ITEM_FIELDS).eq("reporter_id", current_user["id"])
            .order("created_at", desc=True).execute().data or [])
    return [to_item(row, client) for row in rows]


@router.get("/{item_id}", summary="One item with its history")
def get_item(item_id: UUID, current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    client = get_supabase_admin()
    found = client.table("items").select(ITEM_FIELDS).eq("id", str(item_id)).maybe_single().execute()
    row = found.data if found else None
    allowed = row and (row["reporter_id"] == current_user["id"] or current_user["role"] == "admin" or row["status"] == "found")
    if not allowed:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="We can't find this item.")
    history = (client.table("status_history").select("old_status, new_status, note, created_at")
               .eq("item_id", str(item_id)).order("created_at", desc=False).execute().data or [])
    return {"item": to_item(row, client), "history": history}
