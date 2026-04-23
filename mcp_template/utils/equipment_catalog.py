"""Load, normalize, score, and map equipment catalog rows (not MCP tool registration)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from mcp_template.models.equipment import (
    EquipmentDetailsResult,
    EquipmentSummary,
    SpecEntry,
)

_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "equipment.json"
_RE_ANSI = re.compile(r"['\u2019]")  # normalize quotes for search


def load_equipment_data() -> tuple[list[str], list[dict[str, Any]]]:
    with _DATA_PATH.open(encoding="utf-8") as f:
        raw = json.load(f)
    return raw["categories"], raw["items"]


def norm(s: str) -> str:
    return _RE_ANSI.sub(" ", s.lower()).strip()


def capacity_for_filter(specs: dict[str, Any]) -> float | None:
    """Single numeric for capacity_min/max: prefer platform height, then lift capacity, then CFM."""
    if "platform_height_ft" in specs:
        return float(specs["platform_height_ft"])
    if "capacity_lbs" in specs:
        return float(specs["capacity_lbs"])
    if "cfm" in specs:
        return float(specs["cfm"])
    if "rated_operating_capacity_lbs" in specs:
        return float(specs["rated_operating_capacity_lbs"])
    return None


def item_search_blob(it: dict[str, Any]) -> str:
    feats = " ".join(it.get("key_features") or [])
    return " ".join(
        [
            str(it.get("name", "")),
            str(it.get("category", "")),
            str(it.get("subcategory", "")),
            str(it.get("brand", "")),
            str(it.get("model", "")),
            str(it.get("short_description", "")),
            feats,
        ]
    )


def score_query(query: str, it: dict[str, Any]) -> int:
    if not query.strip():
        return 0
    q = norm(query)
    words = [w for w in re.split(r"\s+", q) if len(w) > 1 or w.isdigit()]
    if not words:
        return 0
    blob = norm(item_search_blob(it))
    score = 0
    for w in words:
        if w in blob:
            score += 2
    if norm(q).replace(" ", "") in blob.replace(" ", ""):
        score += 3
    return score


def row_to_summary(it: dict[str, Any]) -> EquipmentSummary:
    specs = it.get("specs") or {}
    ps = specs.get("power_source")
    ph = specs.get("platform_height_ft")
    return EquipmentSummary(
        sku=it["sku"],
        name=it["name"],
        category=it["category"],
        subcategory=it["subcategory"],
        brand=it["brand"],
        model=it["model"],
        daily_rate=it["daily_rate"],
        weekly_rate=it["weekly_rate"],
        monthly_rate=it["monthly_rate"],
        image_url=it["image_url"],
        short_description=it["short_description"],
        tag=it.get("tag", "CORE SOLUTIONS"),
        power_source=str(ps) if ps is not None else None,
        platform_height_ft=float(ph) if ph is not None else None,
    )


def row_to_details(it: dict[str, Any]) -> EquipmentDetailsResult:
    specs_raw = it.get("specs") or {}
    pretty: list[SpecEntry] = []
    for k, v in specs_raw.items():
        label = k.replace("_", " ").title()
        pretty.append(SpecEntry(key=label, value=str(v)))
    return EquipmentDetailsResult(
        sku=it["sku"],
        name=it["name"],
        category=it["category"],
        subcategory=it["subcategory"],
        brand=it["brand"],
        model=it["model"],
        daily_rate=it["daily_rate"],
        weekly_rate=it["weekly_rate"],
        monthly_rate=it["monthly_rate"],
        image_url=it["image_url"],
        short_description=it["short_description"],
        key_features=list(it.get("key_features") or []),
        tag=it.get("tag", "CORE SOLUTIONS"),
        specs=pretty,
    )


def build_sku_index(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {str(r["sku"]).upper(): r for r in rows}


def search_equipment_rows(
    rows: list[dict[str, Any]],
    *,
    query: str,
    category: str | None,
    brand: str | None,
    power_source: str | None,
    capacity_min: float | None,
    capacity_max: float | None,
    max_daily_rate: int | None,
    limit: int,
) -> list[dict[str, Any]]:
    results = list(rows)

    if category:
        cat_n = norm(category)
        results = [
            r
            for r in results
            if cat_n in norm(r.get("category", "")) or norm(r.get("category", "")) in cat_n
        ]

    if brand:
        br = norm(brand)
        results = [r for r in results if br in norm(r.get("brand", ""))]

    if power_source:
        ps = norm(power_source)

        def _ps_match(r: dict[str, Any]) -> bool:
            s = (r.get("specs") or {}).get("power_source")
            return bool(s) and ps in norm(str(s))

        results = [r for r in results if _ps_match(r)]

    if max_daily_rate is not None:
        results = [r for r in results if int(r.get("daily_rate", 0)) <= max_daily_rate]

    if capacity_min is not None or capacity_max is not None:

        def _cap_ok(r: dict[str, Any]) -> bool:
            cap = capacity_for_filter(r.get("specs") or {})
            if cap is None:
                return True
            if capacity_min is not None and cap < capacity_min:
                return False
            if capacity_max is not None and cap > capacity_max:
                return False
            return True

        results = [r for r in results if _cap_ok(r)]

    if query.strip():
        scored: list[tuple[int, dict[str, Any]]] = []
        for r in results:
            s = score_query(query, r)
            scored.append((s, r))
        scored.sort(key=lambda x: (-x[0], x[1].get("daily_rate", 0)))
        if any(s > 0 for s, _ in scored):
            results = [r for s, r in scored if s > 0]
        else:
            results = [r for _, r in sorted(scored, key=lambda x: x[1].get("daily_rate", 0))]

    if len(results) > limit:
        results = results[:limit]

    return results


def resolve_item_by_sku(
    sku: str,
    *,
    rows: list[dict[str, Any]],
    by_sku: dict[str, dict[str, Any]],
) -> dict[str, Any] | None:
    u = sku.strip().upper()
    it = by_sku.get(u) or by_sku.get(re.sub(r"\s+", "-", sku.strip()).upper())
    if it:
        return it
    low = sku.strip().lower()
    found = [r for r in rows if low in r["sku"].lower() or low in (r.get("name") or "").lower()]
    if len(found) == 1:
        return found[0]
    return None
