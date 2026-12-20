// Contact.jsx — public contact form.
// Messages are saved by Django and appear inside the admin and
// superadmin panels, where they can be read and deleted.

import { useState } from "react";
import { api } from "../api";

function Contact() {
  const [form, setForm] = useState({
    name: "", email: "", subject: "", message: "",
  });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setMessage("");
    setError("");
    setBusy(true);
    try {
      const data = await api("/contact/", { method: "POST", body: form });
      setMessage(data.message);
      setForm({ name: "", email: "", subject: "", message: "" });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <form className="form-card" onSubmit={submit}>
        <p className="eyebrow">Contact</p>
        <h1>Send us a message</h1>
        <p className="form-text">
          Admins read these inside their panel — try it, then log in
          as admin and watch your message appear.
        </p>

        {message && <div className="alert success">{message}</div>}
        {error && <div className="alert error">{error}</div>}

        <label>
          Your name
          <input name="name" value={form.name} onChange={change}
            placeholder="Full name" required />
        </label>
        <label>
          Email
          <input type="email" name="email" value={form.email}
            onChange={change} placeholder="you@example.com" required />
        </label>
        <label>
          Subject
          <input name="subject" value={form.subject} onChange={change}
            placeholder="What is this about?" required />
        </label>
        <label>
          Message
          <textarea name="message" value={form.message} onChange={change}
            placeholder="Write your message..." rows="5" required />
        </label>

        <button className="btn btn-block" disabled={busy}>
          {busy ? "Sending..." : "Send Message"}
        </button>
      </form>
    </main>
  );
}

export default Contact;
