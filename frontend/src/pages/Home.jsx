// Home.jsx — landing page. It explains the three panels and
// sends each person to his own login door.

import { Link } from "react-router-dom";
import { PANEL_PATH, useAuth } from "../auth";

const PANELS = [
  {
    role: "user",
    title: "User Panel",
    text: "Your own space. View and edit your profile, change your password, and manage only your own account.",
    login: "/login",
  },
  {
    role: "admin",
    title: "Admin Panel",
    text: "Manage normal users: see, edit or remove their accounts and read contact messages. Admins cannot touch other admins.",
    login: "/admin/login",
  },
  {
    role: "superadmin",
    title: "Superadmin Panel",
    text: "Full control. Manage admins and users, create admin accounts, and change anyone's role.",
    login: "/superadmin/login",
  },
];

function Home() {
  const { user } = useAuth();

  return (
    <main>
      <section className="hero">
        <p className="eyebrow">React · Django · MySQL</p>
        <h1>
          One website.
          <br />
          <span className="gradient-text">Three panels.</span>
        </h1>
        <p className="hero-text">
          PanelSpace gives every person exactly the access his role
          deserves — users manage themselves, admins manage users,
          and the superadmin manages everyone.
        </p>
        <div className="hero-actions">
          {user ? (
            <Link to={PANEL_PATH[user.role]} className="btn">
              Open My Panel
            </Link>
          ) : (
            <>
              <Link to="/register" className="btn">Create Account</Link>
              <Link to="/login" className="btn btn-outline">User Login</Link>
            </>
          )}
        </div>
      </section>

      <section className="section">
        <h2>Choose your door</h2>
        <p className="section-text">
          Each role has its own login page and its own dashboard.
          An account only works at its own door.
        </p>
        <div className="card-grid">
          {PANELS.map((panel) => (
            <article key={panel.role} className={`panel-card accent-${panel.role}`}>
              <span className={`badge badge-${panel.role}`}>{panel.role}</span>
              <h3>{panel.title}</h3>
              <p>{panel.text}</p>
              <Link to={panel.login} className="card-link">
                {panel.title} login →
              </Link>
            </article>
          ))}
        </div>
      </section>

      <section className="section">
        <h2>How the permission ladder works</h2>
        <div className="ladder">
          <div className="ladder-row">
            <span className="badge badge-superadmin">superadmin</span>
            <p>Sees, edits and removes <strong>admins and users</strong>. Creates admins. Changes roles.</p>
          </div>
          <div className="ladder-row">
            <span className="badge badge-admin">admin</span>
            <p>Sees, edits and removes <strong>users only</strong>. Cannot touch another admin or the superadmin.</p>
          </div>
          <div className="ladder-row">
            <span className="badge badge-user">user</span>
            <p>Sees, edits and removes <strong>only himself</strong>. Nobody else's data is even visible.</p>
          </div>
        </div>
        <p className="section-text">
          These rules are enforced in Django on the server — not just
          hidden in React — so they hold even if someone calls the
          API directly.
        </p>
      </section>
    </main>
  );
}

export default Home;
