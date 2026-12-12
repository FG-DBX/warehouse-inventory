import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import type { LoginResponse, User } from '../types';

interface AuthState {
  token: string | null;
  user: User | null;
}

const initialState: AuthState = {
  token: null,
  user: null,
};

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setCredentials(state, action: PayloadAction<LoginResponse>) {
      state.token = action.payload.token;
      state.user = action.payload.user;
    },
    clearCredentials(state) {
      state.token = null;
      state.user = null;
    },
  },
});

export const {setCredentials, clearCredentials} = authSlice.actions;
export const selectToken = (state: {auth: AuthState}) => state.auth.token;
export const selectUser = (state: {auth: AuthState}) => state.auth.user;
export default authSlice.reducer;
