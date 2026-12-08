import { createContext, ReactNode, useContext, useState } from "react";
import { api, Session, setToken } from "./api";

type AuthCtx = {
  session: Session | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, fullName: string,
             password: string) => Promise<void>;
  logout: () => void;
};

const Ctx = createContext<AuthCtx>(null!);
const KEY = "library.session";

function load(): Session | null {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? "null");
    if (s) setToken(s.token);
    return s;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(load);

  const save = (s: Session | null) => {
    setToken(s?.token ?? null);
    setSession(s);
    try {
      if (s) localStorage.setItem(KEY, JSON.stringify(s));
      else localStorage.removeItem(KEY);
    } catch { /* приватный режим браузера */ }
  };

  const login = async (email: string, password: string) => {
    const r = await api<{ access_token: string; role: string;
      full_name: string }>("/auth/login", "POST", { email, password });
    save({ token: r.access_token, role: r.role, fullName: r.full_name });
  };

  const register = async (email: string, fullName: string,
                          password: string) => {
    await api("/auth/register", "POST",
              { email, full_name: fullName, password });
    await login(email, password);
  };

  return (
    <Ctx.Provider value={{ session, login, register,
                           logout: () => save(null) }}>
      {children}
    </Ctx.Provider>
  );
}

export const useAuth = () => useContext(Ctx);
