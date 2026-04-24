"""Equipment rental MCP tools — backed by live EquipmentShare APIs."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from mcp_template.models.equipment import (
    BrowseEquipmentResult,
    CategoryInfo,
    EquipmentClassDetail,
    EquipmentClassSummary,
    ListCategoriesResult,
)
from mcp_template.resources.equipment_widgets import WIDGET_URI
from mcp_template.utils.eqs_api import (
    fetch_equipment_class_detail,
    fetch_equipment_classes,
    fetch_top_level_categories,
    strip_html,
)

_ANNOTATIONS = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True)


def register_equipment(mcp: FastMCP) -> None:
    # Fetch top-level categories once at startup so detail lookups can enrich
    # equipment classes with a human-readable category description.
    try:
        _raw_cats = fetch_top_level_categories()
    except Exception:
        _raw_cats = []

    _cat_by_id: dict[str, dict] = {c["categoryid"]: c for c in _raw_cats}

    def _make_category_info(c: dict) -> CategoryInfo:
        img = (c.get("primary-image") or {}).get("url", "")
        desc = strip_html(c.get("description") or "")
        groups = [g["name"] for g in (c.get("solution-group") or [])]
        return CategoryInfo(
            id=c["categoryid"],
            name=c["name"],
            slug=c.get("slug", ""),
            image_url=img,
            description=desc,
            solution_groups=groups,
        )

    @mcp.tool(
        annotations=_ANNOTATIONS,
        structured_output=True,
        meta={"ui": {"resourceUri": WIDGET_URI}},
    )
    def list_categories() -> ListCategoriesResult:
        """
        Shows the user a browsable grid of all top-level equipment rental categories.

        WHEN TO CALL: User wants to browse, doesn't know what's available, or asks "what do you have?".

        WIDGET ALREADY SHOWS: Category grid with photos — do not list categories in your text.

        YOUR TEXT RESPONSE (2-3 sentences):
        - Open with a warm line framing EquipmentShare as the go-to rental source.
        - Invite them to tap a category or describe their job.
        - Hint that you can search by type, size, or power source.
        """
        if _raw_cats:
            cats = [_make_category_info(c) for c in _raw_cats]
        else:
            # Fallback: re-fetch if startup fetch failed
            cats = [_make_category_info(c) for c in fetch_top_level_categories()]
        return ListCategoriesResult(categories=cats)

    @mcp.tool(
        annotations=_ANNOTATIONS,
        structured_output=True,
        meta={"ui": {"resourceUri": WIDGET_URI}},
    )
    def browse_equipment(
        category_id: str = Field(
            ...,
            description="Numeric category ID from list_categories (e.g. '7' for Aerial Work Platforms).",
        ),
        category_name: str = Field(
            default="",
            description="Human-readable category name for display — pass it from list_categories.",
        ),
    ) -> BrowseEquipmentResult:
        """
        Shows all equipment classes within a category as a browsable card grid.

        WHEN TO CALL: User clicks a category tile, or asks about a specific equipment type.

        WIDGET ALREADY SHOWS: Equipment cards with image and name — do not list items in your text.

        YOUR TEXT RESPONSE (2-3 sentences):
        - Call out 1-2 standout options by name with a one-phrase reason.
        - Invite the user to tap a card for full details or ask to narrow down.
        """
        try:
            classes = fetch_equipment_classes(category_id)
        except Exception as exc:
            return BrowseEquipmentResult(
                items=[],
                count=0,
                category_name=category_name or "Equipment",
                message=f"Could not load equipment: {exc}",
            )

        items = [
            EquipmentClassSummary(
                equipment_class_id=ec["equipment_class_id"],
                name=ec["name"],
                image_url=ec.get("primary_image_url", ""),
                slug=ec.get("slug", ""),
                category_name=ec.get("category_name", ""),
                category_name_hierarchy=ec.get("category_name_hierarchy", []),
            )
            for ec in classes
        ]

        display_name = category_name or (_cat_by_id.get(category_id, {}).get("name", "Equipment"))
        return BrowseEquipmentResult(
            items=items,
            count=len(items),
            category_name=display_name,
            message="" if items else "No equipment found in this category.",
        )

    @mcp.tool(
        annotations=_ANNOTATIONS,
        structured_output=True,
        meta={"ui": {"resourceUri": WIDGET_URI}},
    )
    def get_equipment_details(
        equipment_class_id: int = Field(
            ...,
            description="Numeric equipment class ID from browse_equipment results.",
        ),
    ) -> EquipmentClassDetail:
        """
        Shows full details for a single piece of equipment.

        WHEN TO CALL: User taps a card or asks about a specific machine by name.

        WIDGET ALREADY SHOWS: Hero image, category path, and description — do not repeat these verbatim.

        YOUR TEXT RESPONSE (3-4 sentences):
        - Lead with the best use case for this machine.
        - Mention one standout feature or spec.
        - Offer to compare alternatives or help the user decide.
        """
        try:
            ec = fetch_equipment_class_detail(equipment_class_id)
        except Exception as exc:
            return EquipmentClassDetail(
                equipment_class_id=equipment_class_id,
                name="",
                image_url="",
                slug="",
                category_name="",
                category_name_hierarchy=[],
                description=f"Could not load equipment details: {exc}",
            )

        if not ec:
            return EquipmentClassDetail(
                equipment_class_id=equipment_class_id,
                name="",
                image_url="",
                slug="",
                category_name="",
                category_name_hierarchy=[],
                description="Equipment not found.",
            )

        # Enrich with top-level category description
        hierarchy_ids = ec.get("category_id_hierarchy", [])
        top_id = str(hierarchy_ids[0]) if hierarchy_ids else ""
        cat = _cat_by_id.get(top_id, {})
        description = strip_html(cat.get("description") or "")

        return EquipmentClassDetail(
            equipment_class_id=ec["equipment_class_id"],
            name=ec["name"],
            image_url=ec.get("primary_image_url", ""),
            slug=ec.get("slug", ""),
            category_name=ec.get("category_name", ""),
            category_name_hierarchy=ec.get("category_name_hierarchy", []),
            description=description,
        )
