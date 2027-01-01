import { useState } from "react";
import Register from "./Register.jsx";
import Login from "./Login.jsx";
import Dashboard from "./Dashboard.jsx";
import Admin from "./Admin.jsx";

export default function App() {
  const [token, setToken] = useState(null);
  const [username, setUsername] = useState(null);
  const [page, setPage] = useState("login");

  function handleLoggedIn(newToken, who) {
    setToken(newToken);
    setUsername(who);
    setPage("dashboard");
  }

  function handleLogout() {
    setToken(null);
    setUsername(null);
    setPage("login");
  }

  const loggedIn = token !== null;

  return (
    <div className="app-shell">
      <header className="topbar" id="top">
        <a className="brand" href="#top" aria-label="Bank home">
          <span className="brand-mark" aria-hidden="true">B</span>
          <span className="brand-copy">
            <strong>Bank</strong>
          </span>
        </a>

        {loggedIn ? (
          <div className="topbar-actions">
            <nav className="primary-nav" aria-label="Main navigation">
              <button
                className={page === "dashboard" ? "nav-link active" : "nav-link"}
                aria-current={page === "dashboard" ? "page" : undefined}
                onClick={() => setPage("dashboard")}
              >
                Overview
              </button>
              <button
                className={page === "admin" ? "nav-link active" : "nav-link"}
                aria-current={page === "admin" ? "page" : undefined}
                onClick={() => setPage("admin")}
              >
                Admin
              </button>
            </nav>
            <div className="account-menu">
              <span className="avatar" aria-hidden="true">
                {username?.[0]?.toUpperCase()}
              </span>
              <span className="account-name">{username}</span>
              <button className="text-button" onClick={handleLogout}>Sign out</button>
            </div>
          </div>
        ) : null}
      </header>

      {loggedIn ? (
        <main className="main-content">
          {page === "dashboard" && <Dashboard token={token} />}
          {page === "admin" && <Admin token={token} />}
        </main>
      ) : (
        <main className="main-content auth-layout">
          <section className="auth-column">
            {page === "register" ? (
              <Register onGoToLogin={() => setPage("login")} />
            ) : (
              <Login
                onLoggedIn={handleLoggedIn}
                onGoToRegister={() => setPage("register")}
              />
            )}
          </section>
        </main>
      )}
    </div>
  );
}
