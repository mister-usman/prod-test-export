import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export default function LoginPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("customer@demo.test");
  const [password, setPassword] = useState("CustomerPass123!");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      if (mode === "login") await login(email, password);
      else await register({ email, password, full_name: fullName || email });
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    }
  };

  return (
    <div className="panel" style={{ maxWidth: 420, margin: "2rem auto" }}>
      <h1 style={{ fontFamily: "Fraunces, serif", marginTop: 0 }}>
        {mode === "login" ? "Welcome back" : "Create account"}
      </h1>
      <p className="muted">Demo customer: customer@demo.test / CustomerPass123!</p>
      <form className="stack" onSubmit={submit}>
        {mode === "register" && (
          <input
            placeholder="Full name"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            required
          />
        )}
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        {error && <p className="error">{error}</p>}
        <button type="submit" className="btn primary">
          {mode === "login" ? "Sign in" : "Register"}
        </button>
      </form>
      <button
        type="button"
        className="btn ghost"
        style={{ marginTop: "1rem" }}
        onClick={() => setMode(mode === "login" ? "register" : "login")}
      >
        {mode === "login" ? "Need an account? Register" : "Have an account? Sign in"}
      </button>
    </div>
  );
}
