import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export default function Login() {
  const { user, login } = useAuth();
  const nav = useNavigate();
  const [f, setF] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  if (user) return <Navigate to="/" replace />;

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try { await login(f.username, f.password); nav("/"); } catch (x) { setError(x.message); }
  };
  return (
    <main style={{ margin: "auto" }}>
      <form className="card login" onSubmit={submit}>
        <h2>Sign in</h2>
        {error && <p className="err">{error}</p>}
        <label htmlFor="u">Username</label>
        <input id="u" value={f.username} onChange={(e) => setF({ ...f, username: e.target.value })} required autoFocus />
        <label htmlFor="p">Password</label>
        <input id="p" type="password" value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} required />
        <p><button>Sign in</button></p>
        <p className="muted">Demo: user / user123, agent1 / agent123, admin / admin123</p>
      </form>
    </main>
  );
}
