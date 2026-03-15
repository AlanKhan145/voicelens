import { create } from "zustand";

export interface User {
  id: string;
  email: string;
  name: string;
  avatar?: string;
}

interface AuthState {
  user: User | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshToken: () => Promise<void>;
}

// Store accessToken in memory only (NOT localStorage) for XSS protection.
// Refresh token uses httpOnly cookie (handled by browser automatically).

const API_URL = import.meta.env.VITE_API_URL ?? "/api";

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  accessToken: null,
  isAuthenticated: false,

  login: async (email: string, password: string) => {
    const res = await fetch(`${API_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
      credentials: "include",
    });
    if (!res.ok) throw new Error("Login failed");
    const data = await res.json();
    set({
      user: data.user ?? { id: data.user_id, email, name: email.split("@")[0] },
      accessToken: data.access_token,
      isAuthenticated: true,
    });
  },

  logout: async () => {
    try {
      const { accessToken } = get();
      await fetch(`${API_URL}/auth/logout`, {
        method: "POST",
        headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : {},
        credentials: "include",
      });
    } finally {
      set({ user: null, accessToken: null, isAuthenticated: false });
    }
  },

  refreshToken: async () => {
    const res = await fetch(`${API_URL}/auth/refresh`, {
      method: "POST",
      credentials: "include",
    });
    if (!res.ok) throw new Error("Refresh failed");
    const data = await res.json();
    set({
      accessToken: data.access_token,
      user: data.user ?? get().user,
    });
  },
}));
