"""Prove that the item is yours, then meet and confirm the handover."""

from datetime import datetime, timezone
import hmac
import re
import secrets
from typing import Any, Dict
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth import get_current_user
from app.db import get_supabase_admin
from app.ml.matching import SHOW_FROM, score_match
from app.models import (
    ClaimCreateRequest, ClaimCreateResponse, ClaimSummary, ClaimVerifyRequest, ClaimVerifyResponse,
    HandoverConfirmRequest, HandoverConfirmResponse, ItemStatus, MyClaimsResponse,
)
from app.notifications import notify_user_by_id
from app.routes.matches import get_own_lost_item
from app.services.reports import MATCH_FIELDS

router = APIRouter()
handover_router = APIRouter(prefix="/handover", tags=["Handover"])

MAX_VERIFY_ATTEMPTS = 3
_CODE_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0, O, 1 or I
_SMALL_WORDS = {"a", "an", "the", "my", "is", "it", "its", "of"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _error(code: int, detail: str) -> HTTPException:
    return HTTPException(code, detail=detail)


def simple_answer(text: str) -> str:
    """'A red Keychain!' and 'red keychain' are the same answer."""
    words = re.findall(r"\w+", text.casefold())
    return " ".join([w for w in words if w not in _SMALL_WORDS] or words)


def new_code() -> str:
    letters = [secrets.choice(_CODE_LETTERS) for _ in range(8)]
    return "".join(letters[:4]) + "-" + "".join(letters[4:])


def read_code(text: str) -> str:
    letters = re.sub(r"[^A-Z0-9]", "", text.upper())
    return f"{letters[:4]}-{letters[4:]}" if len(letters) == 8 else text.strip()


def _one(query: Any) -> Dict[str, Any]:
    result = query.maybe_single().execute()
    return (result.data if result else None) or {}


def _attempts_used(client: Any, user_id: str, found_id: str) -> int:
    """Count all wrong answers of this person for this item. A new lost report doesn't give new tries."""
    rows = client.table("claims").select("attempts").eq("claimant_id", user_id).eq("found_item_id", found_id).execute().data or []
    return sum(r.get("attempts") or 0 for r in rows)


@router.post("", response_model=ClaimCreateResponse, status_code=status.HTTP_201_CREATED, summary="Start a claim")
def create_claim(payload: ClaimCreateRequest, current_user: Dict[str, Any] = Depends(get_current_user)) -> ClaimCreateResponse:
    client = get_supabase_admin()
    lost_id, found_id, user_id = str(payload.lost_item_id), str(payload.found_item_id), current_user["id"]
    lost = get_own_lost_item(client, payload.lost_item_id, {**current_user, "role": "student"})
    found = _one(client.table("items").select(MATCH_FIELDS).eq("id", found_id).eq("kind", "found"))
    if not found or found["status"] != "found" or lost["status"] != "lost":
        raise _error(400, "This item is not open any more.")
    if found["reporter_id"] == user_id:
        raise _error(400, "You reported this item yourself.")
    result = score_match(lost, found)
    if not result or result.score < SHOW_FROM:
        raise _error(403, "This item doesn't match your report.")

    question = _one(client.table("item_secrets").select("question").eq("item_id", found_id)).get("question")
    if not question:
        raise _error(404, "The finder's question is missing. Please ask the campus desk.")
    left = MAX_VERIFY_ATTEMPTS - _attempts_used(client, user_id, found_id)
    if left <= 0:
        raise _error(409, "You used all 3 tries. Please go to the campus desk.")

    claim = _one(client.table("claims").select("id").eq("lost_item_id", lost_id).eq("found_item_id", found_id))
    if not claim:
        claim = {"id": str(uuid4()), "lost_item_id": lost_id, "found_item_id": found_id, "claimant_id": user_id,
                 "score": result.score, "attempts": 0, "created_at": _now()}
        client.table("claims").insert(claim).execute()
    return ClaimCreateResponse(claim_id=claim["id"], question=question, attempts_left=left)


@router.post("/{claim_id}/verify", response_model=ClaimVerifyResponse, summary="Answer the finder's question")
def verify_claim(claim_id: UUID, payload: ClaimVerifyRequest, current_user: Dict[str, Any] = Depends(get_current_user)) -> ClaimVerifyResponse:
    client = get_supabase_admin()
    claim = _one(client.table("claims").select("*").eq("id", str(claim_id)))
    if not claim or claim["claimant_id"] != current_user["id"]:
        raise _error(404, "We can't find this claim.")
    if claim.get("verified_at"):
        return ClaimVerifyResponse(verified=True, qr_token=claim["qr_token"])

    found_id = claim["found_item_id"]
    used = _attempts_used(client, current_user["id"], found_id)
    if used >= MAX_VERIFY_ATTEMPTS:
        raise _error(409, "You used all 3 tries. Please go to the campus desk.")
    found = _one(client.table("items").select("reporter_id, category, status, location_id").eq("id", found_id))
    if found.get("status") != "found":
        raise _error(409, "Another person has already claimed this item. Please go to the campus desk.")
    secret = _one(client.table("item_secrets").select("answer").eq("item_id", found_id))

    if not hmac.compare_digest(simple_answer(payload.answer).encode(), simple_answer(secret.get("answer", "")).encode()):
        client.table("claims").update({"attempts": (claim.get("attempts") or 0) + 1}).eq("id", str(claim_id)).execute()
        return ClaimVerifyResponse(verified=False, attempts_left=MAX_VERIFY_ATTEMPTS - used - 1)

    # Only one person can change the item from "found" to "matched".
    changed = client.table("items").update({"status": "matched"}).eq("id", found_id).eq("status", "found").execute()
    if not changed.data:
        raise _error(409, "Another person has already claimed this item. Please go to the campus desk.")
    client.table("items").update({"status": "matched"}).eq("id", claim["lost_item_id"]).execute()
    code = new_code()
    client.table("claims").update({"verified_at": _now(), "qr_token": code}).eq("id", str(claim_id)).execute()

    # The code goes only to the owner. The finder must get it from the owner, in person.
    data = {"category": found.get("category"), "location_id": found.get("location_id")}
    notify_user_by_id("handover_ready", current_user["id"], data, client)
    notify_user_by_id("claim_received", found["reporter_id"], data, client)
    return ClaimVerifyResponse(verified=True, qr_token=code)


@router.get("/mine", response_model=MyClaimsResponse, summary="My claims")
def get_my_claims(current_user: Dict[str, Any] = Depends(get_current_user)) -> MyClaimsResponse:
    client = get_supabase_admin()
    rows = client.table("claims").select("*").eq("claimant_id", current_user["id"]).order("created_at", desc=True).execute().data or []
    return MyClaimsResponse(claims=[ClaimSummary(
        id=c["id"], lost_item_id=c["lost_item_id"], found_item_id=c["found_item_id"], score=c.get("score"),
        verified=bool(c.get("verified_at")), returned=bool(c.get("returned_at")),
        qr_token=c.get("qr_token") if not c.get("returned_at") else None, created_at=c["created_at"]) for c in rows])


@handover_router.post("/confirm", response_model=HandoverConfirmResponse, summary="Confirm the handover")
def confirm_handover(payload: HandoverConfirmRequest, current_user: Dict[str, Any] = Depends(get_current_user)) -> HandoverConfirmResponse:
    client = get_supabase_admin()
    wrong = _error(404, "This code is not right for an item you found.")
    claim = _one(client.table("claims").select("*").eq("qr_token", read_code(payload.qr_token)))
    if not claim:
        raise wrong
    found = _one(client.table("items").select("reporter_id, category").eq("id", claim["found_item_id"]))
    if found.get("reporter_id") != current_user["id"] and current_user["role"] != "admin":
        raise wrong
    if claim.get("returned_at"):
        raise _error(409, "This item was already given back.")

    client.table("claims").update({"returned_at": _now()}).eq("id", claim["id"]).execute()
    for item_id in (claim["lost_item_id"], claim["found_item_id"]):
        client.table("items").update({"status": "returned"}).eq("id", item_id).execute()
    for person in (claim["claimant_id"], found["reporter_id"]):
        notify_user_by_id("returned", person, {"category": found.get("category")}, client)
    return HandoverConfirmResponse(status=ItemStatus.RETURNED, category=found.get("category"))
