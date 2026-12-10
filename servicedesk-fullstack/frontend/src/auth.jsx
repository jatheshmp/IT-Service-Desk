import { createContext, useContext, useEffect, useState } from "react";
import { api, getToken, setToken } from "./api";

const AuthCtx = createContext(null);
export const useAuth = () => useContext(AuthCtx);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(!getToken());

  useEffect(() => {
    if (!getToken()) return;
    api.get("/auth/me/").then(setUser).catch(() => setToken(null)).finally(() => setReady(true));
  }, []);

  const login = async (username, password) => {
    const data = await api.post("/auth/login/", { username, password });
    setToken(data.token);
    setUser(data.user);
  };
  const logout = async () => {
    try { await api.post("/auth/logout/"); } catch { /* token may already be invalid */ }
    setToken(null);
    setUser(null);
  };

  const isSupport = user && (user.role === "agent" || user.role === "admin");
  return <AuthCtx.Provider value={{ user, ready, login, logout, isSupport }}>{children}</AuthCtx.Provider>;
}
