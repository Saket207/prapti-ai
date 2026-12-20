"""Demo mode: serves the photos, like Supabase Storage does in the real app."""

from fastapi import APIRouter, HTTPException, Response

from app.demo.store import public_file, signed_file

router = APIRouter(prefix="/demo", include_in_schema=False)


def _answer(found, cache: str) -> Response:
    if not found:
        raise HTTPException(404, detail="Photo not found.")
    return Response(found[0], media_type=found[1], headers={"Cache-Control": cache, "X-Content-Type-Options": "nosniff"})


@router.get("/storage/v1/object/public/blurred/{path:path}")
def safe_photo(path: str) -> Response:
    return _answer(public_file(path), "public, max-age=3600")


@router.get("/original/{token}")
def original_photo(token: str) -> Response:
    return _answer(signed_file(token), "no-store")
