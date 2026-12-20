"""The Prapti server. Start it with: uvicorn app.main:app --reload"""

from contextlib import asynccontextmanager
import logging
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.routes.admin import router as admin_router
from app.routes.claims import handover_router, router as claims_router
from app.routes.items import router as items_router
from app.routes.matches import router as matches_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("prapti")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.DEMO_MODE:
        from app.demo.seed import fill_demo

        logger.info("Demo mode. Everything is in memory and no email is sent.")
        fill_demo()
    yield


app = FastAPI(
    title="Prapti API",
    description="Campus lost and found. It matches photos and words, hides private details, and proves who the owner is.",
    version="2.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted({settings.FRONTEND_URL.rstrip("/"), "http://localhost:3000", "http://127.0.0.1:3000"}),
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
    max_age=600,
)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    first = (exc.errors() or [{}])[0]
    field = str((first.get("loc") or ["request"])[-1]).replace("_", " ")
    return JSONResponse(status_code=422, content={"detail": f"Please check the field '{field}'."})


@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Error in %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Something went wrong. Please try again."})


@app.get("/health", tags=["System"], summary="Is the server alive?")
def health() -> Dict[str, Any]:
    return {"status": "ok", "demo": settings.DEMO_MODE}


app.include_router(items_router, prefix="/items", tags=["Items"])
app.include_router(matches_router, prefix="/matches", tags=["Matches"])
app.include_router(claims_router, prefix="/claims", tags=["Claims"])
app.include_router(handover_router)
app.include_router(admin_router, prefix="/admin", tags=["Campus desk"])

if settings.DEMO_MODE:
    from app.demo.files import router as demo_files

    app.include_router(demo_files)
