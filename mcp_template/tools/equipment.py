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
from mcp_template.resources.equipment_widgets import WIDGET_URI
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
        meta={"ui": {"resourceUri": WIDGET_URI}},
    )
    def list_categories() -> ListCategoriesResult:
        """
        Shows the user a browsable category grid of all available equipment types.

        WHEN TO CALL: User wants to browse, doesn't know what's available, or asks a general "what do you have?" question.

        WIDGET ALREADY SHOWS: The full category grid with item counts — do not list or repeat categories in your text.

        YOUR TEXT RESPONSE (2-3 sentences max):
        - Open with a warm, confident line that frames EquipmentShare as the go-to rental source.
        - Invite them to tap a category or describe their job so you can find the right machine.
        - Hint that you can also search by height, power source, brand, or budget if they know what they need.
        - Tone: knowledgeable rental expert helping a contractor, not a database readout.
        """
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
        meta={"ui": {"resourceUri": WIDGET_URI}},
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
        """
        Searches the rental catalog and displays a results grid in the widget.

        WHEN TO CALL: User mentions a job, equipment type, height, brand, power source, or budget. Also call when the user clicks a category in the category browser widget.

        WIDGET ALREADY SHOWS: Cards with image, name, brand/model, platform height, and daily rate — do not list items or repeat prices in your text.

        YOUR TEXT RESPONSE (2-3 sentences max):
        - If results found: call out 1-2 standout options by name with a one-phrase reason why (e.g. "the Genie GS-1932 is a top pick for tight indoor aisles"). Mention the price range naturally. Invite them to tap a card for full specs or ask to narrow down.
        - If no results: apologize briefly, suggest one or two ways to broaden the search (remove a filter, try a related category), and offer to search again.
        - Tone: helpful site foreman who knows the inventory, not a search engine printout.
        """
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
        meta={"ui": {"resourceUri": WIDGET_URI}},
    )
    def get_equipment_details(
        sku: str = Field(
            ...,
            description="The SKU of the item to show, e.g. AWP-ELSC-19N, from a prior search result.",
        ),
    ) -> EquipmentDetailsResult:
        """
        Shows full specs, pricing, and features for a single piece of equipment in the widget.

        WHEN TO CALL: User taps a card, asks about a specific SKU, or requests full details/specs on a named item.

        WIDGET ALREADY SHOWS: Hero image, SKU, daily/weekly/4-week rates, description, spec table, and key features — do not repeat any of this verbatim in your text.

        YOUR TEXT RESPONSE (3-4 sentences max):
        - Lead with the best use case for this machine — who rents it, what job it's perfect for.
        - Mention one standout spec or feature that makes it worth considering (e.g. narrow width, zero emissions, reach).
        - Give a brief pricing comment — is the weekly rate a good deal vs daily? Is it budget-friendly for its class?
        - Close with an action: offer to compare it with alternatives, check availability, or help them decide if it fits their job.
        - Tone: trusted equipment advisor closing a rental, not a spec sheet narrator.
        """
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
