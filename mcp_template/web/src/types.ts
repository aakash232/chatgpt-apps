export interface CategoryInfo {
  id: string
  name: string
  slug: string
  image_url: string
  description: string
  solution_groups: string[]
}

export interface ListCategoriesResult {
  categories: CategoryInfo[]
}

export interface EquipmentClassSummary {
  equipment_class_id: number
  name: string
  image_url: string
  slug: string
  category_name: string
  category_name_hierarchy: string[]
}

export interface BrowseEquipmentResult {
  items: EquipmentClassSummary[]
  count: number
  category_name: string
  message: string
}

export interface EquipmentClassDetail {
  equipment_class_id: number
  name: string
  image_url: string
  slug: string
  category_name: string
  category_name_hierarchy: string[]
  description: string
}

export type View =
  | { type: 'categories'; data: ListCategoriesResult }
  | { type: 'results';    data: BrowseEquipmentResult }
  | { type: 'detail';     data: EquipmentClassDetail }
