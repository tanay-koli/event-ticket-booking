import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate(location.state?.from || "/", { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (demoEmail, demoPass) => {
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <main className="mx-auto flex min-h-[calc(100vh-81px)] max-w-md flex-col justify-center px-4 py-12">
      <p className="text-xs font-semibold uppercase tracking-widest text-royal-400">
        Sign in to Tixly
      </p>
      <h1 className="mt-1 font-display text-4xl font-bold tracking-tight text-ink">
        Welcome back
      </h1>
      <p className="mt-2 text-sm text-muted">
        Log in to explore upcoming shows, pick seat tiers, and manage passes.
      </p>

      <form onSubmit={handleSubmit} className="card mt-7 space-y-4">
        {error && (
          <p className="rounded-2xl border border-danger/30 bg-danger/15 px-4 py-3 text-sm text-rose-200">
            {error}
          </p>
        )}
        <div>
          <label className="label" htmlFor="email">
            Email
          </label>
          <input
            id="email"
            type="email"
            required
            autoComplete="email"
            className="input"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </div>
        <div>
          <label className="label" htmlFor="password">
            Password
          </label>
          <input
            id="password"
            type="password"
            required
            autoComplete="current-password"
            className="input"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>
        <button type="submit" disabled={loading} className="btn-primary w-full">
          {loading ? "Logging in…" : "Log in"}
        </button>

        <div className="border-t border-white/10 pt-4">
          <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-muted">
            Quick fill demo credentials
          </p>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => fillDemo("demo@example.com", "demo-password")}
              className="btn-ghost px-3 py-2 text-xs"
            >
              Demo User
            </button>
            <button
              type="button"
              onClick={() => fillDemo("admin@example.com", "admin-password")}
              className="btn-ghost px-3 py-2 text-xs"
            >
              Demo Admin
            </button>
          </div>
        </div>
      </form>

      <p className="mt-6 text-center text-sm text-muted">
        New here?{" "}
        <Link to="/register" className="font-semibold text-royal-400 underline">
          Create an account
        </Link>
      </p>
    </main>
  );
}
