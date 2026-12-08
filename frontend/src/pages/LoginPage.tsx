import { FormEvent, useState } from "react";
import { useAuth } from "../auth";

export function LoginPage() {
  const { login, register } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      if (mode === "login") await login(email, password);
      else await register(email, fullName, password);
      window.location.hash = "/catalog";
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <section className="auth-box">
      <div className="tabs">
        <button className={mode === "login" ? "tab active" : "tab"}
                onClick={() => setMode("login")}>Вход</button>
        <button className={mode === "register" ? "tab active" : "tab"}
                onClick={() => setMode("register")}>Регистрация</button>
      </div>
      <form onSubmit={submit} className="form">
        <label>E-mail
          <input type="email" required value={email}
                 onChange={(e) => setEmail(e.target.value)} /></label>
        {mode === "register" && (
          <label>ФИО
            <input required minLength={2} value={fullName}
                   onChange={(e) => setFullName(e.target.value)} /></label>
        )}
        <label>Пароль
          <input type="password" required minLength={mode === "login" ? 1 : 8}
                 value={password}
                 onChange={(e) => setPassword(e.target.value)} /></label>
        {error && <div className="note err">{error}</div>}
        <button>{mode === "login" ? "Войти" : "Зарегистрироваться"}</button>
      </form>
    </section>
  );
}
