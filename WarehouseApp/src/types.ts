export type Role = 'admin' | 'clerk';
export type MoveType = 'IN' | 'OUT';

export interface Product {
  id: number;
  name: string;
  sku: string;
  price: number;
  category: string;
  unit: string;
  threshold: number;
}

export interface Warehouse {
  id: number;
  name: string;
  address: string;
  manager: string;
  phone: string;
}

export interface StockRow {
  id: number;
  product: Product;
  warehouse: Warehouse;
  qty: number;
  updatedAt: string;
}

export interface Operator {
  id: number;
  name: string;
}

export interface Movement {
  id: number;
  type: MoveType;
  product: Product;
  warehouse: Warehouse;
  qty: number;
  party?: string;
  note?: string;
  operator: Operator | null;
  createdAt: string;
}

export interface AlertItem {
  id: string;
  product: Product;
  warehouse: Warehouse;
  qty: number;
  threshold: number;
  at: string;
}

export interface User {
  id: number;
  name: string;
  login: string;
  role: Role;
  active: boolean;
}

export interface MovePayload {
  type: MoveType;
  productId: number;
  warehouseId: number;
  qty: number;
  party?: string;
  note?: string;
}

export interface LoginResponse {
  token: string;
  user: User;
}

export interface ApiError {
  error?: string;
  code?: string;
  available?: number;
  detail?: string;
}
