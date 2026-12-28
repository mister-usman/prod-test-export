import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { api, type User } from "./api";

type AuthState = {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: { email: string; password: string; full_name: string }) => Promise<void>;
  logout: () => void;
};

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("access"));

  useEffect(() => {
    if (!token) return;
    api.me(token).then((u) => setUser({ ...u, profile: u.profile })).catch(() => {
      localStorage.removeItem("access");
      setToken(null);
    });
  }, [token]);

  const value = useMemo<AuthState>(
    () => ({
      user,
      token,
      async login(email, password) {
        const res = await api.login({ email, password });
        localStorage.setItem("access", res.access);
        setToken(res.access);
        const full = await api.me(res.access);
        setUser(full);
      },
      async register(payload) {
        const res = await api.register(payload);
        localStorage.setItem("access", res.access);
        setToken(res.access);
        const full = await api.me(res.access);
        setUser(full);
      },
      logout() {
        localStorage.removeItem("access");
        setToken(null);
        setUser(null);
      },
    }),
    [user, token]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("AuthProvider required");
  return ctx;
}
