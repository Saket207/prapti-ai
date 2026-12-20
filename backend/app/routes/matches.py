"""Look again for matches for a lost report."""

from typing import Any, Dict
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth import get_current_user
from app.db import get_supabase_admin
from app.models import MatchesListResponse
from app.services.reports import MATCH_FIELDS, find_matches

router = APIRouter()


def get_own_lost_item(client: Any, lost_id: UUID, user: Dict[str, Any]) -> Dict[str, Any]:
    found = client.table("items").select(MATCH_FIELDS).eq("id", str(lost_id)).eq("kind", "lost").maybe_single().execute()
    row = found.data if found else None
    if not row or (row["reporter_id"] != user["id"] and user["role"] != "admin"):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="We can't find this lost report.")
    return row


@router.get("/{lost_id}", response_model=MatchesListResponse, summary="Best matches for a lost item")
def get_matches(lost_id: UUID, current_user: Dict[str, Any] = Depends(get_current_user)) -> MatchesListResponse:
    client = get_supabase_admin()
    return MatchesListResponse(matches=find_matches(client, get_own_lost_item(client, lost_id, current_user)))
