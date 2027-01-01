// Everything that talks to the backend lives here, in ONE place.
// Components never call fetch() directly -- they call these functions.
const BASE_URL = "http://127.0.0.1:8000";

// A small helper that does the fetch, checks the response, and turns
// a failed request into a JavaScript Error with a readable message.
// This mirrors how the Python scripts we wrote check r.status_code.
async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    // FastAPI error responses look like {"detail": "..."} or
    // {"error": "..."} (that second one is from the rate limiter).
    const message = data.detail || data.error || `Request failed (${res.status})`;
    throw new Error(message);
  }
  return data;
}

// Builds the Authorization header, the same way the curl/requests
// examples did: "Bearer <token>".
function authHeaders(token) {
  return { Authorization: `Bearer ${token}` };
}

export function register(username, password) {
  return request("/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
}

export function login(username, password) {
  // /login expects FORM data (OAuth2 standard), not JSON -- exactly
  // like the curl -d "username=...&password=..." examples earlier.
  // URLSearchParams builds that encoding for us.
  const body = new URLSearchParams({ username, password });
  return request("/login", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
}

export function getBalance(token) {
  return request("/balance", { headers: authHeaders(token) });
}

export function deposit(token, amount) {
  return request("/deposit", {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders(token) },
    body: JSON.stringify({ amount }),
  });
}

export function listUsers(token) {
  return request("/admin/users", { headers: authHeaders(token) });
}

export function getUserById(token, userId) {
  return request(`/admin/users/${userId}`, { headers: authHeaders(token) });
}

export function promoteUser(token, userId) {
  return request(`/admin/users/${userId}/promote`, {
    method: "POST",
    headers: authHeaders(token),
  });
}
