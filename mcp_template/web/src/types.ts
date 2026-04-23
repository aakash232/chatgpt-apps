export interface CategoryInfo {
  name: string;
  count: number;
}

export interface ListCategoriesResult {
  categories: CategoryInfo[];
  total_items: number;
}

export interface EquipmentSummary {
  sku: string;
  name: string;
  category: string;
  subcategory: string;
  brand: string;
  model: string;
  daily_rate: number;
  weekly_rate: number;
  monthly_rate: number;
  image_url: string;
  short_description: string;
  tag: string;
  power_source: string | null;
  platform_height_ft: number | null;
}

export interface SearchEquipmentResult {
  items: EquipmentSummary[];
  count: number;
  message: string;
  query: string;
}

export interface SpecEntry {
  key: string;
  value: string;
}

export interface EquipmentDetailsResult {
  sku: string;
  name: string;
  category: string;
  subcategory: string;
  brand: string;
  model: string;
  daily_rate: number;
  weekly_rate: number;
  monthly_rate: number;
  image_url: string;
  short_description: string;
  key_features: string[];
  tag: string;
  specs: SpecEntry[];
}

export type View =
  | { type: 'categories'; data: ListCategoriesResult }
  | { type: 'results'; data: SearchEquipmentResult }
  | { type: 'detail'; data: EquipmentDetailsResult };
