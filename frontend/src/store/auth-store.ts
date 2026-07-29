import { create } from "zustand";
import { persist } from "zustand/middleware";

import { AUTH_TOKEN_KEY, REFRESH_TOKEN_KEY } from "@/constants";
import { authService } from "@/services/auth-service";
import type { LoginPayload, TokenPair, User } from "@/types/user";

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (payload: LoginPayload) => Promise<void>;
  logout: () => void;
  hydrateUser: () => Promise<void>;
  setTokens: (tokens: TokenPair) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,

      setTokens: (tokens) => {
        localStorage.setItem(AUTH_TOKEN_KEY, tokens.access_token);
        localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
      },

      login: async (payload) => {
        set({ isLoading: true });
        try {
          const tokens = await authService.login(payload);
          localStorage.setItem(AUTH_TOKEN_KEY, tokens.access_token);
          localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
          const user = await authService.me();
          set({ user, isAuthenticated: true, isLoading: false });
        } catch (error) {
          set({ isLoading: false });
          throw error;
        }
      },

      logout: () => {
        localStorage.removeItem(AUTH_TOKEN_KEY);
        localStorage.removeItem(REFRESH_TOKEN_KEY);
        set({ user: null, isAuthenticated: false });
      },

      hydrateUser: async () => {
        const token = typeof window !== "undefined" ? localStorage.getItem(AUTH_TOKEN_KEY) : null;
        if (!token) return;
        set({ isLoading: true });
        try {
          const user = await authService.me();
          set({ user, isAuthenticated: true, isLoading: false });
        } catch {
          set({ user: null, isAuthenticated: false, isLoading: false });
        }
      },
    }),
    {
      name: "jobpilot-auth-storage",
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated }),
    },
  ),
);
