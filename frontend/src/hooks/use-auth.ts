"use client";

import { useEffect } from "react";

import { useAuthStore } from "@/store/auth-store";

/** Convenience hook: exposes auth store state and hydrates the session once on mount. */
export function useAuth() {
  const { user, isAuthenticated, isLoading, login, logout, hydrateUser } = useAuthStore();

  useEffect(() => {
    if (!isAuthenticated) {
      hydrateUser();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return { user, isAuthenticated, isLoading, login, logout };
}
