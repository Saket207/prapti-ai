"""All tests run in demo mode: no real database, no keys, no emails."""

import os
from pathlib import Path
import sys

os.environ["DEMO_MODE"] = "true"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

PHOTOS = Path(__file__).resolve().parents[2] / "evaluation" / "photos"


@pytest.fixture(scope="session")
def api():
    from app.main import app

    with TestClient(app) as client:
        yield client


def as_person(name: str) -> dict:
    return {"Authorization": f"Bearer demo-{name}"}


def photo(name: str) -> dict:
    return {"photo": (name, (PHOTOS / name).read_bytes(), "image/webp")}
