"""Pydantic models for equipment rental catalog tools (structured tool output)."""

from pydantic import BaseModel

__all__ = [
    "CategoryInfo",
    "ListCategoriesResult",
    "EquipmentSummary",
    "SearchEquipmentResult",
    "SpecEntry",
    "EquipmentDetailsResult",
]


class CategoryInfo(BaseModel):
    name: str
    count: int


class ListCategoriesResult(BaseModel):
    categories: list[CategoryInfo]
    total_items: int


class EquipmentSummary(BaseModel):
    sku: str
    name: str
    category: str
    subcategory: str
    brand: str
    model: str
    daily_rate: int
    weekly_rate: int
    monthly_rate: int
    image_url: str
    short_description: str
    tag: str
    power_source: str | None = None
    platform_height_ft: float | None = None


class SearchEquipmentResult(BaseModel):
    items: list[EquipmentSummary]
    count: int
    message: str = ""
    query: str = ""


class SpecEntry(BaseModel):
    key: str
    value: str


class EquipmentDetailsResult(BaseModel):
    sku: str
    name: str
    category: str
    subcategory: str
    brand: str
    model: str
    daily_rate: int
    weekly_rate: int
    monthly_rate: int
    image_url: str
    short_description: str
    key_features: list[str]
    tag: str
    specs: list[SpecEntry]
