// Register.jsx — public sign-up. This always creates a USER
// account. Admin accounts are created by the superadmin inside
// his panel — nobody can register himself as admin.

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";

function Register() {
  const [form, setForm] = useState({
    first_name: "", last_name: "", username: "", email: "",
    phone: "", city: "", password: "", confirmPassword: "",
  });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setMessage("");
    setError("");
    if (form.password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }
    if (form.password !== form.confirmPassword) {
      setError("Passwords do not match.");
      return;
    }
    setBusy(true);
    try {
      const { confirmPassword, ...body } = form;
      const data = await api("/register/", { method: "POST", body });
      setMessage(data.message);
      setTimeout(() => navigate("/login"), 1100);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <form className="form-card form-wide" onSubmit={submit}>
        <p className="eyebrow">Register</p>
        <h1>Create your account</h1>
        <p className="form-text">
          New accounts start as <strong>users</strong>. An admin or
          superadmin can promote you later from their panel.
        </p>

        {message && <div className="alert success">{message}</div>}
        {error && <div className="alert error">{error}</div>}

        <div className="form-row">
          <label>
            First name
            <input name="first_name" value={form.first_name}
              onChange={change} placeholder="Ali" />
          </label>
          <label>
            Last name
            <input name="last_name" value={form.last_name}
              onChange={change} placeholder="Khan" />
          </label>
        </div>
        <div className="form-row">
          <label>
            Username *
            <input name="username" value={form.username}
              onChange={change} placeholder="ali_khan" required />
          </label>
          <label>
            Email *
            <input type="email" name="email" value={form.email}
              onChange={change} placeholder="you@example.com" required />
          </label>
        </div>
        <div className="form-row">
          <label>
            Phone
            <input name="phone" value={form.phone}
              onChange={change} placeholder="0300-1234567" />
          </label>
          <label>
            City
            <input name="city" value={form.city}
              onChange={change} placeholder="Lahore" />
          </label>
        </div>
        <div className="form-row">
          <label>
            Password *
            <input type="password" name="password" value={form.password}
              onChange={change} placeholder="Minimum 8 characters" required />
          </label>
          <label>
            Confirm password *
            <input type="password" name="confirmPassword"
              value={form.confirmPassword} onChange={change}
              placeholder="Repeat password" required />
          </label>
        </div>

        <button className="btn btn-block" disabled={busy}>
          {busy ? "Creating..." : "Create Account"}
        </button>
        <p className="form-foot">
          Already have an account? <Link to="/login">User login</Link>
        </p>
      </form>
    </main>
  );
}

export default Register;
