import { useState, useEffect } from "react";
import { getUserById, listUsers, promoteUser } from "./api.js";

function formatAmount(amount) {
  return Number(amount).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export default function Admin({ token }) {
  const [users, setUsers] = useState(null);
  const [listError, setListError] = useState(null);
  const [userId, setUserId] = useState("");
  const [selectedUser, setSelectedUser] = useState(null);
  const [lookupError, setLookupError] = useState(null);
  const [lookingUp, setLookingUp] = useState(false);
  const [promotingId, setPromotingId] = useState(null);

  async function refreshUsers() {
    try {
      const data = await listUsers(token);
      setUsers(data);
      setListError(null);
    } catch (err) {
      setListError(err.message);
      setUsers(null);
    }
  }

  useEffect(() => {
    refreshUsers();
  }, []);

  async function lookupUser(id) {
    setLookupError(null);
    setSelectedUser(null);
    setLookingUp(true);
    try {
      const data = await getUserById(token, id);
      setSelectedUser(data);
      setUserId(String(data.id));
    } catch (err) {
      setLookupError(err.message);
    } finally {
      setLookingUp(false);
    }
  }

  async function handleLookup(e) {
    e.preventDefault();
    const id = Number(userId);
    if (!Number.isInteger(id) || id < 1) {
      setSelectedUser(null);
      setLookupError("Enter a valid user ID.");
      return;
    }
    await lookupUser(id);
  }

  async function handlePromote(id) {
    setPromotingId(id);
    setListError(null);
    try {
      const updatedUser = await promoteUser(token, id);
      setSelectedUser((current) => current?.id === id ? updatedUser : current);
      await refreshUsers();
    } catch (err) {
      setListError(err.message);
    } finally {
      setPromotingId(null);
    }
  }

  return (
    <>
      <div className="page-heading">
        <h1>Admin</h1>
      </div>

      <section className="panel lookup-panel">
        <div className="section-heading">
          <h2>Check user by ID</h2>
          <span className="lookup-icon" aria-hidden="true">⌕</span>
        </div>
        <form className="lookup-form" onSubmit={handleLookup}>
          <div className="lookup-input-wrap">
            <label htmlFor="user-id">User ID</label>
            <input
              id="user-id"
              type="number"
              min="1"
              step="1"
              inputMode="numeric"
              placeholder="e.g. 1042"
              value={userId}
              onChange={(e) => setUserId(e.target.value)}
              required
            />
          </div>
          <button className="button button-primary" type="submit" disabled={lookingUp}>
            {lookingUp ? "Checking…" : "Check"}
            {!lookingUp && <span aria-hidden="true">→</span>}
          </button>
        </form>

        {lookupError && <p className="inline-error" role="alert">{lookupError}</p>}
        {selectedUser && (
          <div className="user-result" aria-live="polite">
            <div className="result-avatar" aria-hidden="true">
              {selectedUser.username[0]?.toUpperCase()}
            </div>
            <div className="result-main">
              <span className="result-kicker">#{selectedUser.id}</span>
              <strong>{selectedUser.username}</strong>
              <div className="role-list">
                {selectedUser.roles.length ? selectedUser.roles.map((role) => (
                  <span className="role-pill" key={role}>{role}</span>
                )) : <span className="role-pill muted">No roles</span>}
              </div>
            </div>
            <div className="result-balance">
              <span>Current balance</span>
              <strong>Rs. {formatAmount(selectedUser.balance)}</strong>
            </div>
          </div>
        )}
      </section>

      <section className="panel users-panel">
        <div className="section-heading users-heading">
          <h2>Users</h2>
          {users && <span className="count-pill">{users.length} users</span>}
        </div>

        {listError && <p className="inline-error" role="alert">{listError}</p>}
        {users === null && !listError && <p className="empty-state">Loading…</p>}
        {users?.length === 0 && <p className="empty-state">No users found yet.</p>}
        {users?.length > 0 && (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>User</th>
                  <th>ID</th>
                  <th>Role</th>
                  <th>Balance</th>
                  <th><span className="visually-hidden">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id}>
                    <td>
                      <div className="table-user">
                        <span className="table-avatar" aria-hidden="true">{user.username[0]?.toUpperCase()}</span>
                        <strong>{user.username}</strong>
                      </div>
                    </td>
                    <td className="muted-cell">#{user.id}</td>
                    <td>
                      <div className="role-list">
                        {user.roles.length ? user.roles.map((role) => (
                          <span className="role-pill" key={role}>{role}</span>
                        )) : <span className="muted-cell">—</span>}
                      </div>
                    </td>
                    <td className="table-balance">Rs. {formatAmount(user.balance)}</td>
                    <td className="table-actions">
                      <button type="button" className="text-button" onClick={() => lookupUser(user.id)}>
                        View
                      </button>
                      {!user.roles.includes("admin") && (
                        <button
                          type="button"
                          className="promote-button"
                          onClick={() => handlePromote(user.id)}
                          disabled={promotingId === user.id}
                        >
                          {promotingId === user.id ? "Updating…" : "Promote to admin"}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}
