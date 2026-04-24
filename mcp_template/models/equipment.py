"""Pydantic models for equipment rental tools — shaped for the live EQS APIs."""

from pydantic import BaseModel

__all__ = [
    "CategoryInfo",
    "ListCategoriesResult",
    "EquipmentClassSummary",
    "BrowseEquipmentResult",
    "EquipmentClassDetail",
]


class CategoryInfo(BaseModel):
    id: str
    name: str
    slug: str
    image_url: str
    description: str
    solution_groups: list[str]


class ListCategoriesResult(BaseModel):
    categories: list[CategoryInfo]


class EquipmentClassSummary(BaseModel):
    equipment_class_id: int
    name: str
    image_url: str
    slug: str
    category_name: str
    category_name_hierarchy: list[str]


class BrowseEquipmentResult(BaseModel):
    items: list[EquipmentClassSummary]
    count: int
    category_name: str
    message: str = ""


class EquipmentClassDetail(BaseModel):
    equipment_class_id: int
    name: str
    image_url: str
    slug: str
    category_name: str
    category_name_hierarchy: list[str]
    description: str
