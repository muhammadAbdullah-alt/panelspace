// Login.jsx — ONE component, three doors.
// App.jsx renders it with portal="user" | "admin" | "superadmin".
// The portal is sent to Django, which refuses the login if the
// account's role does not match this door.

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { LOGIN_PATH, PANEL_PATH, useAuth } from "../auth";

const DOORS = {
  user: {
    title: "User Login",
    text: "Welcome back. Log in to open your user panel.",
  },
  admin: {
    title: "Admin Login",
    text: "For admin accounts only. Manage users and contact messages.",
  },
  superadmin: {
    title: "Superadmin Login",
    text: "Full control: admins, users, roles and messages.",
  },
};

function Login({ portal }) {
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  const { saveLogin } = useAuth();
  const door = DOORS[portal];

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const data = await api("/login/", {
        method: "POST",
        body: { ...form, portal },
      });
      saveLogin(data);
      navigate(PANEL_PATH[data.user.role]);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <form className={`form-card accent-${portal}`} onSubmit={submit}>
        <span className={`badge badge-${portal}`}>{portal}</span>
        <h1>{door.title}</h1>
        <p className="form-text">{door.text}</p>

        {error && <div className="alert error">{error}</div>}

        <label>
          Username
          <input name="username" value={form.username} onChange={change}
            placeholder="Enter username" required autoComplete="username" />
        </label>
        <label>
          Password
          <input type="password" name="password" value={form.password}
            onChange={change} placeholder="Enter password" required
            autoComplete="current-password" />
        </label>

        <button className="btn btn-block" disabled={busy}>
          {busy ? "Checking..." : `Login as ${portal}`}
        </button>

        <div className="door-links">
          {Object.keys(DOORS)
            .filter((role) => role !== portal)
            .map((role) => (
              <Link key={role} to={LOGIN_PATH[role]}>
                {DOORS[role].title}
              </Link>
            ))}
          {portal === "user" && <Link to="/register">Register</Link>}
        </div>
      </form>
    </main>
  );
}

export default Login;
