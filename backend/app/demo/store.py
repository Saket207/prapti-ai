"""
Demo mode: a small copy of the Supabase client that lives in memory.

It supports only the calls that Prapti uses. All people here are invented.
"""

from copy import deepcopy
from datetime import datetime, timezone
import secrets
import threading
import time
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

from app.config import settings

DEMO_PEOPLE: Dict[str, Dict[str, str]] = {
    "demo-owner": {"id": "11111111-1111-4111-8111-111111111111", "full_name": "Ananya", "email": "ananya@example.com", "role": "student"},
    "demo-finder": {"id": "22222222-2222-4222-8222-222222222222", "full_name": "Rahul", "email": "rahul@example.com", "role": "student"},
    "demo-desk": {"id": "33333333-3333-4333-8333-333333333333", "full_name": "Campus desk", "email": "desk@example.com", "role": "admin"},
}

_lock = threading.RLock()
_tables: Dict[str, List[Dict[str, Any]]] = {}
_files: Dict[Tuple[str, str], Tuple[bytes, str]] = {}
_signed: Dict[str, Tuple[str, float]] = {}


def reset() -> None:
    """Start again with the three demo people and nothing else."""
    with _lock:
        _tables.clear()
        _files.clear()
        _signed.clear()
        _tables.update({name: [] for name in ("items", "item_secrets", "claims", "status_history")})
        _tables["profiles"] = [dict(p) for p in DEMO_PEOPLE.values()]


def _log_status(item_id: str, old: Optional[str], new: str, when: Optional[str] = None) -> None:
    """In the real database, a trigger does this."""
    _tables["status_history"].append({
        "id": len(_tables["status_history"]) + 1, "item_id": item_id, "old_status": old, "new_status": new,
        "note": None, "created_at": when or datetime.now(timezone.utc).isoformat()})


class Query:
    def __init__(self, table: str) -> None:
        self._table, self._action, self._values = table, "select", None
        self._filters: List[Any] = []
        self._columns: Optional[List[str]] = None
        self._order: Optional[Tuple[str, bool]] = None
        self._range: Optional[Tuple[int, int]] = None
        self._single = False

    def select(self, columns: str = "*") -> "Query":
        self._columns = None if columns.strip() == "*" else [c.strip() for c in columns.split(",")]
        return self

    def insert(self, values: Any) -> "Query":
        self._action, self._values = "insert", values
        return self

    def update(self, values: Dict[str, Any]) -> "Query":
        self._action, self._values = "update", values
        return self

    def delete(self) -> "Query":
        self._action = "delete"
        return self

    def eq(self, column: str, value: Any) -> "Query":
        self._filters.append(lambda row: row.get(column) == value)
        return self

    def order(self, column: str, desc: bool = False) -> "Query":
        self._order = (column, desc)
        return self

    def range(self, start: int, end: int) -> "Query":
        self._range = (start, end)
        return self

    def maybe_single(self) -> "Query":
        self._single = True
        return self

    def execute(self) -> Any:
        with _lock:
            rows = _tables[self._table]
            if self._action == "insert":
                new = [deepcopy(v) for v in (self._values if isinstance(self._values, list) else [self._values])]
                for row in new:
                    if self._table != "item_secrets":
                        row.setdefault("id", str(uuid4()))
                    row.setdefault("created_at", datetime.now(timezone.utc).isoformat())
                    rows.append(row)
                    if self._table == "items":
                        _log_status(row["id"], None, row["status"], row["created_at"])
                return SimpleNamespace(data=deepcopy(new))

            hits = [r for r in rows if all(test(r) for test in self._filters)]
            if self._action == "update":
                for row in hits:
                    if self._table == "items" and self._values.get("status", row["status"]) != row["status"]:
                        _log_status(row["id"], row["status"], self._values["status"])
                    row.update(deepcopy(self._values))
            elif self._action == "delete":
                _tables[self._table] = [r for r in rows if r not in hits]
            if self._order:
                hits = sorted(hits, key=lambda r: str(r.get(self._order[0]) or ""), reverse=self._order[1])
            if self._range:
                hits = hits[self._range[0]:self._range[1] + 1]
            data = [deepcopy(r if not self._columns else {c: r.get(c) for c in self._columns}) for r in hits]
            return SimpleNamespace(data=(data[0] if data else None) if self._single else data)


class Bucket:
    def __init__(self, name: str) -> None:
        self._name = name

    def upload(self, path: str, file: bytes, file_options: Optional[Dict[str, str]] = None) -> None:
        with _lock:
            _files[(self._name, path)] = (file, (file_options or {}).get("content-type", "image/jpeg"))

    def create_signed_url(self, path: str, expires_in: int) -> Dict[str, str]:
        token = secrets.token_urlsafe(24)
        _signed[token] = (path, time.time() + expires_in)
        return {"signedURL": f"{settings.PUBLIC_API_URL.rstrip('/')}/demo/original/{token}"}


class DemoClient:
    def __init__(self) -> None:
        if not _tables:
            reset()
        self.supabase_url = f"{settings.PUBLIC_API_URL.rstrip('/')}/demo"
        self.storage = SimpleNamespace(from_=Bucket)

    def table(self, name: str) -> Query:
        return Query(name)


def public_file(path: str) -> Optional[Tuple[bytes, str]]:
    return _files.get(("blurred", path))


def signed_file(token: str) -> Optional[Tuple[bytes, str]]:
    path, until = _signed.get(token, ("", 0.0))
    return _files.get(("originals", path)) if time.time() < until else None
