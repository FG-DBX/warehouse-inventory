import { configureStore } from '@reduxjs/toolkit';
import { TypedUseSelectorHook, useDispatch, useSelector } from 'react-redux';
import { warehouseApi } from '../api/warehouseApi';
import authReducer from './authSlice';

export const store = configureStore({
  reducer: {
    auth: authReducer,
    [warehouseApi.reducerPath]: warehouseApi.reducer,
  },
  // 无需可序列化检查：日期以 ISO 字符串传入
  middleware: getDefaultMiddleware =>
    getDefaultMiddleware({serializableCheck: false}).concat(warehouseApi.middleware),
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

export const useAppDispatch = () => useDispatch<AppDispatch>();
export const useAppSelector: TypedUseSelectorHook<RootState> = useSelector;
