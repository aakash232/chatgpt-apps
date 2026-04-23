"""Equipment rental browse MCP tools — thin registration over catalog helpers."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from mcp_template.models.equipment import (
    CategoryInfo,
    EquipmentDetailsResult,
    ListCategoriesResult,
    SearchEquipmentResult,
)
from mcp_template.resources.equipment_widgets import (
    CATEGORY_WIDGET_URI,
    DETAIL_WIDGET_URI,
    RESULTS_WIDGET_URI,
)
from mcp_template.utils.equipment_catalog import (
    build_sku_index,
    load_equipment_data,
    resolve_item_by_sku,
    row_to_details,
    row_to_summary,
    search_equipment_rows,
)


def register_equipment(mcp: FastMCP) -> None:
    category_names, rows = load_equipment_data()
    by_sku = build_sku_index(rows)

    @mcp.tool(
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
        structured_output=True,
        meta={"ui": {"resourceUri": CATEGORY_WIDGET_URI}},
    )
    def list_categories() -> ListCategoriesResult:
        """List all equipment rental categories (e.g. Aerial Work Platforms, Earthmoving) with how many items are in the mock catalog for each. Use when the user wants to browse by category or asks what equipment types are available."""
        counts: dict[str, int] = {c: 0 for c in category_names}
        for it in rows:
            cat = it.get("category", "")
            if cat in counts:
                counts[cat] += 1
        out = [CategoryInfo(name=c, count=counts.get(c, 0)) for c in category_names]
        return ListCategoriesResult(categories=out, total_items=len(rows))

    @mcp.tool(
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
        structured_output=True,
        meta={"ui": {"resourceUri": RESULTS_WIDGET_URI}},
    )
    def search_equipment(
        query: str = Field(
            default="",
            description="Free-text search: user intent, e.g. '30ft electric scissor lift indoor' or 'mini excavator for trenching'.",
        ),
        category: str | None = Field(
            default=None,
            description="Exact or partial category name, e.g. 'Aerial Work Platforms' or 'Earthmoving'.",
        ),
        brand: str | None = Field(
            default=None,
            description="Equipment manufacturer to filter by, e.g. 'Genie', 'JLG', 'Takeuchi'.",
        ),
        power_source: str | None = Field(
            default=None,
            description="Filter by power: e.g. 'Electric', 'Diesel', 'Gas', 'Propane'.",
        ),
        capacity_min: float | None = Field(
            default=None,
            description="Minimum capacity: platform height (ft) for lifts, capacity (lbs) for forklifts, or CFM for compressors when applicable.",
        ),
        capacity_max: float | None = Field(
            default=None,
            description="Maximum capacity: same units as capacity_min for that equipment type.",
        ),
        max_daily_rate: int | None = Field(
            default=None,
            description="Only include items with daily rate at or below this amount (USD).",
        ),
        limit: int = Field(default=12, ge=1, le=30, description="Max items to return (default 12)."),
    ) -> SearchEquipmentResult:
        """Search the mock rental catalog by natural language and optional structured filters. Use for any browse or search request: equipment type, height, power, price cap, or brand."""
        results = search_equipment_rows(
            rows,
            query=query,
            category=category,
            brand=brand,
            power_source=power_source,
            capacity_min=capacity_min,
            capacity_max=capacity_max,
            max_daily_rate=max_daily_rate,
            limit=limit,
        )

        if not results:
            return SearchEquipmentResult(
                items=[],
                count=0,
                message="No equipment found matching your criteria. Try broader search terms or remove filters.",
                query=query,
            )

        return SearchEquipmentResult(
            items=[row_to_summary(r) for r in results],
            count=len(results),
            message="",
            query=query,
        )

    @mcp.tool(
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
        structured_output=True,
        meta={"ui": {"resourceUri": DETAIL_WIDGET_URI}},
    )
    def get_equipment_details(
        sku: str = Field(
            ...,
            description="The SKU of the item to show, e.g. AWP-ELSC-19N, from a prior search result.",
        ),
    ) -> EquipmentDetailsResult:
        """Return full details and rate breakdown for one catalog item. Use when the user picks a specific product or asks for specifications."""
        it = resolve_item_by_sku(sku, rows=rows, by_sku=by_sku)
        if not it:
            return EquipmentDetailsResult(
                sku=sku,
                name="",
                category="",
                subcategory="",
                brand="",
                model="",
                daily_rate=0,
                weekly_rate=0,
                monthly_rate=0,
                image_url="",
                short_description="Item not found. Use search_equipment to find a valid SKU.",
                key_features=[],
                tag="",
                specs=[],
            )
        return row_to_details(it)
