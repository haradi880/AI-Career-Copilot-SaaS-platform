import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { TokenResponse, UserResponse } from "../types/api";
import { api } from "../services/api";
import { clearAuthToken } from "../lib/authToken";

type AuthState = {
  accessToken: string | null;
  refreshToken: string | null;
  user: UserResponse | null;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: { email: string; password: string; full_name: string; organization_name: string }) => Promise<void>;
  loadMe: () => Promise<void>;
  logout: () => void;
};

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      async login(email, password) {
        const tokens = await api<TokenResponse>("/auth/login", {
          method: "POST",
          auth: false,
          body: JSON.stringify({ email, password })
        });
        set({ accessToken: tokens.access_token, refreshToken: tokens.refresh_token });
        await useAuthStore.getState().loadMe();
      },
      async register(payload) {
        const tokens = await api<TokenResponse>("/auth/register", {
          method: "POST",
          auth: false,
          body: JSON.stringify(payload)
        });
        set({ accessToken: tokens.access_token, refreshToken: tokens.refresh_token });
        await useAuthStore.getState().loadMe();
      },
      async loadMe() {
        const user = await api<UserResponse>("/auth/me");
        set({ user });
      },
      logout() {
        clearAuthToken();
        set({ accessToken: null, refreshToken: null, user: null });
      }
    }),
    { name: "career-copilot-auth" }
  )
);
