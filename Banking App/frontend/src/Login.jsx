import { useState } from "react";
import { login } from "./api.js";

// onLoggedIn is a function passed down from App.jsx -- this is how a
// child component hands data (the token) back UP to its parent.
export default function Login({ onLoggedIn, onGoToRegister }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const data = await login(username, password); // { access_token, token_type }
      onLoggedIn(data.access_token, username);
    } catch (err) {
      setError(err.message); // e.g. "Wrong username or password"
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-card">
      <h2>Sign in</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="login-username">Username</label>
        <input
          id="login-username"
          autoComplete="username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
        />

        <label htmlFor="login-password">Password</label>
        <input
          id="login-password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <button className="button button-primary full-width auth-submit" type="submit" disabled={submitting}>
          {submitting ? "Signing in…" : "Sign in"}
          {!submitting && <span aria-hidden="true">→</span>}
        </button>
      </form>

      {error && <p className="inline-error" role="alert">{error}</p>}

      <p className="auth-switch">
        <button className="text-button" type="button" onClick={onGoToRegister}>Register</button>
      </p>
    </div>
  );
}
