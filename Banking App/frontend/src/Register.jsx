import { useState } from "react";
import { register } from "./api.js";

// A "controlled component": React state (username, password) holds
// what's in the input boxes, instead of reading the DOM directly.
export default function Register({ onGoToLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState(null);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  // Runs when the form is submitted (button click or Enter key).
  async function handleSubmit(e) {
    e.preventDefault(); // stop the browser's default full-page reload
    setError(null);
    setMessage(null);
    setSubmitting(true);
    try {
      await register(username, password);
      setMessage("Registered! You can log in now.");
    } catch (err) {
      setError(err.message); // e.g. "Username already taken"
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-card">
      <h2>Register</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="register-username">Username</label>
        <input
          id="register-username"
          autoComplete="username"
          minLength="3"
          maxLength="50"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
        />

        <label htmlFor="register-password">Password <span className="label-hint">At least 8 characters</span></label>
        <input
          id="register-password"
          type="password"
          autoComplete="new-password"
          minLength="8"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <button className="button button-primary full-width auth-submit" type="submit" disabled={submitting}>
          {submitting ? "Registering…" : "Register"}
          {!submitting && <span aria-hidden="true">→</span>}
        </button>
      </form>

      {message && <p className="inline-success" role="status">{message}</p>}
      {error && <p className="inline-error" role="alert">{error}</p>}

      <p className="auth-switch">
        <button className="text-button" type="button" onClick={onGoToLogin}>Sign in</button>
      </p>
    </div>
  );
}
