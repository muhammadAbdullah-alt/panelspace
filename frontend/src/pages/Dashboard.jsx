// Dashboard.jsx — ONE component, three different panels.
// What you see depends on your role, and Django only sends the
// data your role is allowed to see:
//   user       -> my profile only
//   admin      -> profile + user accounts + contact messages
//   superadmin -> profile + ALL accounts (admins too) + messages
//                 + create admins + change roles

import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";

const TITLES = {
  user: "User Panel",
  admin: "Admin Panel",
  superadmin: "Superadmin Panel",
};

const EMPTY_ACCOUNT = {
  first_name: "", last_name: "", username: "", email: "",
  phone: "", city: "", password: "", role: "user",
};

function Dashboard({ role }) {
  const { user, updateUser, logout } = useAuth();
  const navigate = useNavigate();

  const [stats, setStats] = useState(null);
  const [accounts, setAccounts] = useState([]);
  const [messages, setMessages] = useState([]);
  const [search, setSearch] = useState("");
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const [profileForm, setProfileForm] = useState(null);
  const [passwordForm, setPasswordForm] = useState({
    current_password: "", new_password: "",
  });
  const [editing, setEditing] = useState(null); // account being edited
  const [creating, setCreating] = useState(false);
  const [createForm, setCreateForm] = useState(EMPTY_ACCOUNT);

  const isManager = role === "admin" || role === "superadmin";

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [statsData, meData] = await Promise.all([
        api("/stats/"),
        api("/me/"),
      ]);
      setStats(statsData);
      updateUser(meData);
      setProfileForm({ ...meData });
      if (isManager) {
        const [usersData, messagesData] = await Promise.all([
          api("/users/"),
          api("/contact-messages/"),
        ]);
        setAccounts(usersData);
        setMessages(messagesData);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
    // updateUser is stable enough for this project
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isManager]);

  useEffect(() => {
    load();
  }, [load]);

  function flash(text) {
    setNotice(text);
    setError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function run(action, successText) {
    try {
      const data = await action();
      flash(successText || data.message || "Done.");
      await load();
      return data;
    } catch (err) {
      setError(err.message);
      setNotice("");
      return null;
    }
  }

  // --- my own profile ---
  async function saveProfile(e) {
    e.preventDefault();
    const data = await run(
      () => api("/me/", { method: "PATCH", body: profileForm }),
      "Your profile has been updated."
    );
    if (data) updateUser(data.user);
  }

  async function savePassword(e) {
    e.preventDefault();
    const data = await run(
      () => api("/me/change-password/", {
        method: "POST",
        body: passwordForm,
      }),
      "Password changed."
    );
    if (data?.token) localStorage.setItem("token", data.token);
    setPasswordForm({ current_password: "", new_password: "" });
  }

  async function deleteMyself() {
    if (!window.confirm("Delete your own account permanently?")) return;
    const data = await run(
      () => api("/me/", { method: "DELETE" }),
      "Account deleted."
    );
    if (data) {
      await logout();
      navigate("/");
    }
  }

  // --- managing other accounts (admin / superadmin) ---
  async function saveEdit(e) {
    e.preventDefault();
    const data = await run(
      () => api(`/users/${editing.id}/`, { method: "PATCH", body: editing }),
      `Account '${editing.username}' updated.`
    );
    if (data) setEditing(null);
  }

  async function deleteAccount(account) {
    if (!window.confirm(`Delete account '${account.username}' permanently?`))
      return;
    await run(
      () => api(`/users/${account.id}/`, { method: "DELETE" }),
      `Account '${account.username}' deleted.`
    );
  }

  async function createAccount(e) {
    e.preventDefault();
    const data = await run(
      () => api("/users/", { method: "POST", body: createForm }),
      `${createForm.role} account '${createForm.username}' created.`
    );
    if (data) {
      setCreating(false);
      setCreateForm(EMPTY_ACCOUNT);
    }
  }

  // --- contact messages ---
  async function toggleRead(msg) {
    await run(
      () => api(`/contact-messages/${msg.id}/`, {
        method: "PATCH",
        body: { is_read: !msg.is_read },
      }),
      msg.is_read ? "Marked as unread." : "Marked as read."
    );
  }

  async function deleteMessage(msg) {
    if (!window.confirm("Delete this message?")) return;
    await run(
      () => api(`/contact-messages/${msg.id}/`, { method: "DELETE" }),
      "Message deleted."
    );
  }

  const visibleAccounts = accounts.filter((a) =>
    `${a.username} ${a.email} ${a.first_name} ${a.last_name}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  if (loading && !profileForm) {
    return <main className="page"><p>Loading your panel...</p></main>;
  }

  return (
    <main className="page dashboard">
      <header className="dash-header">
        <div>
          <span className={`badge badge-${role}`}>{role}</span>
          <h1>{TITLES[role]}</h1>
          <p>
            Welcome, <strong>{user?.username}</strong>.{" "}
            {role === "user" &&
              "You can view and edit only your own account."}
            {role === "admin" &&
              "You manage normal users and contact messages."}
            {role === "superadmin" &&
              "You manage admins, users, roles and messages."}
          </p>
        </div>
        <button className="btn btn-outline" onClick={load}>
          Refresh
        </button>
      </header>

      {notice && <div className="alert success">{notice}</div>}
      {error && <div className="alert error">{error}</div>}

      {stats && (
        <section className="stats-grid">
          <div className="stat-card">
            <span>Accounts you can see</span>
            <strong>{stats.visible_accounts}</strong>
          </div>
          {stats.total_users !== undefined && (
            <div className="stat-card">
              <span>Total users</span>
              <strong>{stats.total_users}</strong>
            </div>
          )}
          {stats.total_admins !== undefined && (
            <div className="stat-card">
              <span>Total admins</span>
              <strong>{stats.total_admins}</strong>
            </div>
          )}
          {stats.contact_messages !== undefined && (
            <div className="stat-card">
              <span>Contact messages</span>
              <strong>
                {stats.contact_messages}
                {stats.unread_messages > 0 &&
                  ` (${stats.unread_messages} unread)`}
              </strong>
            </div>
          )}
        </section>
      )}

      {/* ---------- My profile (every role) ---------- */}
      {profileForm && (
        <section className="card">
          <h2>My Profile</h2>
          <form onSubmit={saveProfile}>
            <div className="form-row">
              <label>
                First name
                <input value={profileForm.first_name}
                  onChange={(e) => setProfileForm({ ...profileForm, first_name: e.target.value })} />
              </label>
              <label>
                Last name
                <input value={profileForm.last_name}
                  onChange={(e) => setProfileForm({ ...profileForm, last_name: e.target.value })} />
              </label>
            </div>
            <div className="form-row">
              <label>
                Username
                <input value={profileForm.username}
                  onChange={(e) => setProfileForm({ ...profileForm, username: e.target.value })} required />
              </label>
              <label>
                Email
                <input type="email" value={profileForm.email}
                  onChange={(e) => setProfileForm({ ...profileForm, email: e.target.value })} required />
              </label>
            </div>
            <div className="form-row">
              <label>
                Phone
                <input value={profileForm.phone}
                  onChange={(e) => setProfileForm({ ...profileForm, phone: e.target.value })} />
              </label>
              <label>
                City
                <input value={profileForm.city}
                  onChange={(e) => setProfileForm({ ...profileForm, city: e.target.value })} />
              </label>
            </div>
            <p className="muted">
              Role: <span className={`badge badge-${role}`}>{role}</span>{" "}
              · Joined {profileForm.date_joined}
            </p>
            <button className="btn">Save My Profile</button>
          </form>

          <hr />
          <h3>Change password</h3>
          <form onSubmit={savePassword}>
            <div className="form-row">
              <label>
                Current password
                <input type="password" value={passwordForm.current_password}
                  onChange={(e) => setPasswordForm({ ...passwordForm, current_password: e.target.value })} required />
              </label>
              <label>
                New password
                <input type="password" value={passwordForm.new_password}
                  onChange={(e) => setPasswordForm({ ...passwordForm, new_password: e.target.value })} required />
              </label>
            </div>
            <button className="btn btn-outline">Change Password</button>
          </form>

          {role !== "superadmin" && (
            <>
              <hr />
              <h3>Danger zone</h3>
              <button className="btn btn-danger" onClick={deleteMyself}>
                Delete My Account
              </button>
            </>
          )}
        </section>
      )}

      {/* ---------- Accounts (admin / superadmin) ---------- */}
      {isManager && (
        <section className="card">
          <div className="card-head">
            <h2>
              {role === "superadmin" ? "All Accounts" : "User Accounts"}
            </h2>
            <div className="card-tools">
              <input
                className="search"
                placeholder="Search name, username, email..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
              <button className="btn btn-small"
                onClick={() => setCreating(!creating)}>
                {creating ? "Cancel" : "+ New Account"}
              </button>
            </div>
          </div>

          {creating && (
            <form className="inline-form" onSubmit={createAccount}>
              <h3>Create account</h3>
              <div className="form-row">
                <label>
                  First name
                  <input value={createForm.first_name}
                    onChange={(e) => setCreateForm({ ...createForm, first_name: e.target.value })} />
                </label>
                <label>
                  Last name
                  <input value={createForm.last_name}
                    onChange={(e) => setCreateForm({ ...createForm, last_name: e.target.value })} />
                </label>
              </div>
              <div className="form-row">
                <label>
                  Username *
                  <input value={createForm.username}
                    onChange={(e) => setCreateForm({ ...createForm, username: e.target.value })} required />
                </label>
                <label>
                  Email *
                  <input type="email" value={createForm.email}
                    onChange={(e) => setCreateForm({ ...createForm, email: e.target.value })} required />
                </label>
              </div>
              <div className="form-row">
                <label>
                  Phone
                  <input value={createForm.phone}
                    onChange={(e) => setCreateForm({ ...createForm, phone: e.target.value })} />
                </label>
                <label>
                  City
                  <input value={createForm.city}
                    onChange={(e) => setCreateForm({ ...createForm, city: e.target.value })} />
                </label>
              </div>
              <div className="form-row">
                <label>
                  Password *
                  <input type="password" value={createForm.password}
                    onChange={(e) => setCreateForm({ ...createForm, password: e.target.value })} required />
                </label>
                <label>
                  Role
                  <select value={createForm.role}
                    onChange={(e) => setCreateForm({ ...createForm, role: e.target.value })}>
                    <option value="user">User</option>
                    {role === "superadmin" && (
                      <option value="admin">Admin</option>
                    )}
                  </select>
                </label>
              </div>
              {role === "admin" && (
                <p className="muted">
                  Admins can create normal users only. Only a
                  superadmin can create admins.
                </p>
              )}
              <button className="btn">Create Account</button>
            </form>
          )}

          {editing && (
            <form className="inline-form" onSubmit={saveEdit}>
              <h3>Edit: {editing.username}</h3>
              <div className="form-row">
                <label>
                  First name
                  <input value={editing.first_name}
                    onChange={(e) => setEditing({ ...editing, first_name: e.target.value })} />
                </label>
                <label>
                  Last name
                  <input value={editing.last_name}
                    onChange={(e) => setEditing({ ...editing, last_name: e.target.value })} />
                </label>
              </div>
              <div className="form-row">
                <label>
                  Username
                  <input value={editing.username}
                    onChange={(e) => setEditing({ ...editing, username: e.target.value })} required />
                </label>
                <label>
                  Email
                  <input type="email" value={editing.email}
                    onChange={(e) => setEditing({ ...editing, email: e.target.value })} required />
                </label>
              </div>
              <div className="form-row">
                <label>
                  Phone
                  <input value={editing.phone}
                    onChange={(e) => setEditing({ ...editing, phone: e.target.value })} />
                </label>
                <label>
                  City
                  <input value={editing.city}
                    onChange={(e) => setEditing({ ...editing, city: e.target.value })} />
                </label>
              </div>
              <div className="form-row">
                {role === "superadmin" && editing.id !== user.id && (
                  <label>
                    Role
                    <select value={editing.role}
                      onChange={(e) => setEditing({ ...editing, role: e.target.value })}>
                      <option value="user">User</option>
                      <option value="admin">Admin</option>
                      <option value="superadmin">Superadmin</option>
                    </select>
                  </label>
                )}
                {editing.id !== user.id && (
                  <label>
                    Account status
                    <select
                      value={editing.is_active ? "active" : "inactive"}
                      onChange={(e) => setEditing({
                        ...editing,
                        is_active: e.target.value === "active",
                      })}>
                      <option value="active">Active (can log in)</option>
                      <option value="inactive">Deactivated (blocked)</option>
                    </select>
                  </label>
                )}
              </div>
              <div className="button-row">
                <button className="btn">Save Changes</button>
                <button type="button" className="btn btn-outline"
                  onClick={() => setEditing(null)}>
                  Cancel
                </button>
              </div>
            </form>
          )}

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th><th>Account</th><th>Contact</th>
                  <th>Role</th><th>Status</th><th>Joined</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {visibleAccounts.map((account) => (
                  <tr key={account.id}>
                    <td>#{account.id}</td>
                    <td>
                      <strong>{account.username}</strong>
                      <br />
                      <span className="muted">
                        {account.first_name} {account.last_name}
                      </span>
                    </td>
                    <td>
                      {account.email}
                      <br />
                      <span className="muted">
                        {account.phone || "—"} · {account.city || "—"}
                      </span>
                    </td>
                    <td>
                      <span className={`badge badge-${account.role}`}>
                        {account.role}
                      </span>
                    </td>
                    <td>{account.is_active ? "Active" : "Deactivated"}</td>
                    <td>{account.date_joined}</td>
                    <td>
                      <div className="button-row">
                        <button className="btn btn-small btn-outline"
                          onClick={() => setEditing({ ...account })}>
                          Edit
                        </button>
                        {account.id !== user.id && (
                          <button className="btn btn-small btn-danger"
                            onClick={() => deleteAccount(account)}>
                            Delete
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
                {visibleAccounts.length === 0 && (
                  <tr>
                    <td colSpan="7" className="muted">
                      No accounts match your search.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* ---------- Contact messages (admin / superadmin) ---------- */}
      {isManager && (
        <section className="card">
          <h2>Contact Messages</h2>
          {messages.length === 0 && (
            <p className="muted">No messages yet. Send one from the Contact page.</p>
          )}
          {messages.map((msg) => (
            <article key={msg.id}
              className={`message ${msg.is_read ? "" : "unread"}`}>
              <div className="message-head">
                <strong>{msg.subject}</strong>
                <span className="muted">{msg.created_at}</span>
              </div>
              <p className="muted">
                From {msg.name} · {msg.email}
                {!msg.is_read && " · NEW"}
              </p>
              <p>{msg.message}</p>
              <div className="button-row">
                <button className="btn btn-small btn-outline"
                  onClick={() => toggleRead(msg)}>
                  {msg.is_read ? "Mark unread" : "Mark read"}
                </button>
                <button className="btn btn-small btn-danger"
                  onClick={() => deleteMessage(msg)}>
                  Delete
                </button>
              </div>
            </article>
          ))}
        </section>
      )}
    </main>
  );
}

export default Dashboard;
