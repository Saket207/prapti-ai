"""Who is calling? Reads the sign-in token and the role of the person."""

import logging
from typing import Any, Dict, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings
from app.db import get_supabase_admin

logger = logging.getLogger("prapti-auth")
security = HTTPBearer(auto_error=False)


def _not_signed_in(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})


def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Dict[str, Any]:
    if not credentials or not credentials.credentials:
        raise _not_signed_in("Please sign in first.")
    token = credentials.credentials

    if settings.DEMO_MODE:
        from app.demo.store import DEMO_PEOPLE

        person = DEMO_PEOPLE.get(token)
        if not person:
            raise _not_signed_in("Choose a demo person first.")
        return {"id": person["id"], "email": person["email"], "role": person["role"]}

    client = get_supabase_admin()
    try:
        user = client.auth.get_user(jwt=token).user
    except Exception as exc:
        logger.warning("Token check failed: %s", exc)
        raise _not_signed_in("Your session has ended. Please sign in again.")
    if not user:
        raise _not_signed_in("Your session has ended. Please sign in again.")

    # The role comes from our own table. Never use user_metadata: every user can change it.
    profile = client.table("profiles").select("role").eq("id", str(user.id)).maybe_single().execute()
    role = (profile.data or {}).get("role") if profile else None
    return {"id": str(user.id), "email": user.email, "role": role or "student"}


def require_admin(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    if current_user["role"] != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="This page is only for the campus desk.")
    return current_user
