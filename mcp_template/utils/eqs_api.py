"""HTTP client for the public EquipmentShare APIs."""

from __future__ import annotations

import json
import re
import urllib.request
from html.parser import HTMLParser
from typing import Any

_CATEGORIES_URL = (
    "https://omnichannel-api.equipmentshare.com/webflow/collections/categories/items?take=500"
)
_EQUIPMENT_CLASSES_URL = (
    "https://api.equipmentshare.com/rental-equipment-search/equipment-classes"
)
_TIMEOUT = 12


class _StripHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self._parts.append(data)

    def result(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self._parts)).strip()


def strip_html(html: str) -> str:
    p = _StripHTML()
    p.feed(html or "")
    return p.result()


def _get(url: str) -> Any:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
        return json.loads(resp.read().decode())


def _post(url: str, body: dict[str, Any]) -> Any:
    data = json.dumps(body).encode()
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
        return json.loads(resp.read().decode())


def fetch_top_level_categories() -> list[dict[str, Any]]:
    """Return top-level categories (no parent) sorted by popularity desc."""
    raw: list[dict[str, Any]] = _get(_CATEGORIES_URL)
    top = [c for c in raw if not c.get("parent-category")]
    top.sort(key=lambda c: c.get("popularity-across-categories") or 0, reverse=True)
    return top


def fetch_equipment_classes(category_id: str, per_page: int = 100) -> list[dict[str, Any]]:
    """Return all equipment classes for a top-level category ID."""
    url = f"{_EQUIPMENT_CLASSES_URL}?page=1&per_page={per_page}"
    body = {
        "filter_by": {"category-id": category_id},
        "sort_by": {"equipment-class-name": "asc"},
    }
    result = _post(url, body)
    return result.get("data", {}).get("equipment_classes", [])


def fetch_equipment_class_detail(equipment_class_id: int) -> dict[str, Any] | None:
    """Return a single equipment class by its numeric ID, or None."""
    url = f"{_EQUIPMENT_CLASSES_URL}?page=1&per_page=1"
    body = {
        "filter_by": {"equipment-class-id": str(equipment_class_id)},
        "sort_by": {"equipment-class-name": "asc"},
    }
    result = _post(url, body)
    classes = result.get("data", {}).get("equipment_classes", [])
    return classes[0] if classes else None
