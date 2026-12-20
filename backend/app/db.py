"""The database client. In demo mode it is a small copy that lives in memory."""

from functools import lru_cache
from typing import Any, Optional

from app.config import settings


@lru_cache(maxsize=1)
def get_supabase_admin() -> Any:
    """The service key can read and write everything, so it stays on the server."""
    if settings.DEMO_MODE:
        from app.demo.store import DemoClient

        return DemoClient()

    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_KEY:
        raise RuntimeError("Add SUPABASE_URL and SUPABASE_SERVICE_KEY to .env, or set DEMO_MODE=true.")
    from supabase import create_client

    return create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)


def build_blurred_public_url(supabase_url: Any, path: Optional[str]) -> Optional[str]:
    """The public address of the safe photo. The original photo has no public address."""
    if not path or not path.strip():
        return None
    return f"{str(supabase_url).rstrip('/')}/storage/v1/object/public/blurred/{path.strip().lstrip('/')}"
