import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';
import { resolveBaseUrl } from '../config';
import type { RootState } from '../store/store';
import type {
  AlertItem,
  ApiError,
  LoginResponse,
  MovePayload,
  MoveType,
  Movement,
  Product,
  Role,
  StockRow,
  User,
  Warehouse,
} from '../types';

type ProductInput = Partial<Omit<Product, 'id'>> & { id?: number };
type WarehouseInput = Partial<Omit<Warehouse, 'id'>> & { id?: number };
type UserInput = { id?: number; name: string; login: string; password?: string; role: Role };

type Fbq = ReturnType<typeof fetchBaseQuery>;

/**
 * 地址在运行时才确定（模拟器 / USB 真机自动探测），所以按地址缓存一个
 * fetchBaseQuery 实例，每次请求前先解析地址。
 */
const queryCache = new Map<string, Fbq>();

function queryFor(baseUrl: string): Fbq {
  let query = queryCache.get(baseUrl);
  if (!query) {
    query = fetchBaseQuery({
      baseUrl,
      prepareHeaders: (headers, { getState }) => {
        const token = (getState() as RootState).auth.token;
        if (token) {
          headers.set('authorization', `Token ${token}`);
        }
        headers.set('accept', 'application/json');
        return headers;
      },
    });
    queryCache.set(baseUrl, query);
  }
  return query;
}

const dynamicBaseQuery: Fbq = (args, api, extraOptions) =>
  resolveBaseUrl().then(baseUrl => queryFor(baseUrl)(args, api, extraOptions));

export const warehouseApi = createApi({
  reducerPath: 'warehouseApi',
  baseQuery: dynamicBaseQuery,
  tagTypes: ['Stock', 'Movement', 'Alert', 'Product', 'Warehouse', 'User'],
  endpoints: build => ({
    login: build.mutation<LoginResponse, {login: string; password: string}>({
      query: ({login, password}) => ({
        url: 'auth/login/',
        method: 'POST',
        body: {username: login, password},
      }),
    }),

    /* ---------- 商品 ---------- */
    getProducts: build.query<Product[], void>({
      query: () => 'products/',
      providesTags: ['Product'],
    }),
    saveProduct: build.mutation<Product, ProductInput>({
      query: ({id, ...body}) =>
        id
          ? {url: `products/${id}/`, method: 'PATCH', body}
          : {url: 'products/', method: 'POST', body},
      invalidatesTags: ['Product', 'Stock', 'Alert'],
    }),
    deleteProduct: build.mutation<void, number>({
      query: id => ({url: `products/${id}/`, method: 'DELETE'}),
      invalidatesTags: ['Product', 'Stock', 'Alert'],
    }),

    /* ---------- 仓库 ---------- */
    getWarehouses: build.query<Warehouse[], void>({
      query: () => 'warehouses/',
      providesTags: ['Warehouse'],
    }),
    saveWarehouse: build.mutation<Warehouse, WarehouseInput>({
      query: ({id, ...body}) =>
        id
          ? {url: `warehouses/${id}/`, method: 'PATCH', body}
          : {url: 'warehouses/', method: 'POST', body},
      invalidatesTags: ['Warehouse', 'Stock', 'Alert'],
    }),
    deleteWarehouse: build.mutation<void, number>({
      query: id => ({url: `warehouses/${id}/`, method: 'DELETE'}),
      invalidatesTags: ['Warehouse', 'Stock', 'Alert'],
    }),

    /* ---------- 库存与预警 ---------- */
    getStock: build.query<
      StockRow[],
      {productId?: number; warehouseId?: number} | void
    >({
      query: params => {
        const query = new URLSearchParams();
        if (params?.productId) {
          query.set('productId', String(params.productId));
        }
        if (params?.warehouseId) {
          query.set('warehouseId', String(params.warehouseId));
        }
        const suffix = query.toString();
        return `stock/${suffix ? `?${suffix}` : ''}`;
      },
      providesTags: ['Stock'],
    }),
    getAlerts: build.query<AlertItem[], void>({
      query: () => 'stock/alerts/',
      providesTags: ['Alert'],
    }),

    /* ---------- 库存变动 ---------- */
    getMovements: build.query<
      Movement[],
      {type?: MoveType; productId?: number; warehouseId?: number} | void
    >({
      query: params => {
        const query = new URLSearchParams();
        if (params?.type) {
          query.set('type', params.type);
        }
        if (params?.productId) {
          query.set('productId', String(params.productId));
        }
        if (params?.warehouseId) {
          query.set('warehouseId', String(params.warehouseId));
        }
        const suffix = query.toString();
        return `movements/${suffix ? `?${suffix}` : ''}`;
      },
      providesTags: ['Movement'],
    }),
    createMovement: build.mutation<{movement: Movement; stock: StockRow}, MovePayload>({
      query: body => ({url: 'movements/', method: 'POST', body}),
      invalidatesTags: ['Stock', 'Movement', 'Alert'],
    }),

    /* ---------- 阈值 ---------- */
    setThreshold: build.mutation<Product, {id: number; threshold: number}>({
      query: ({id, threshold}) => ({
        url: `products/${id}/`,
        method: 'PATCH',
        body: {threshold},
      }),
      invalidatesTags: ['Product', 'Alert'],
    }),

    /* ---------- 账号 ---------- */
    getUsers: build.query<User[], void>({
      query: () => 'users/',
      providesTags: ['User'],
    }),
    saveUser: build.mutation<User, UserInput>({
      query: ({id, ...body}) =>
        id
          ? {url: `users/${id}/`, method: 'PATCH', body}
          : {url: 'users/', method: 'POST', body},
      invalidatesTags: ['User'],
    }),
    toggleUser: build.mutation<User, number>({
      query: id => ({url: `users/${id}/toggle/`, method: 'POST'}),
      invalidatesTags: ['User'],
    }),
  }),
});

export const {
  useLoginMutation,
  useGetProductsQuery,
  useSaveProductMutation,
  useDeleteProductMutation,
  useGetWarehousesQuery,
  useSaveWarehouseMutation,
  useDeleteWarehouseMutation,
  useGetStockQuery,
  useGetAlertsQuery,
  useGetMovementsQuery,
  useCreateMovementMutation,
  useSetThresholdMutation,
  useGetUsersQuery,
  useSaveUserMutation,
  useToggleUserMutation,
} = warehouseApi;

/** 从 Django 错误响应中提取可读文案。 */
export function apiErrorMessage(error: unknown): string {
  const data = (error as {data?: ApiError})?.data;
  if (data?.error) {
    return data.available != null
      ? `${data.error}: доступно ${data.available}`
      : data.error;
  }
  if (data?.detail) {
    return data.detail;
  }
  return 'Нет связи с сервером';
}
