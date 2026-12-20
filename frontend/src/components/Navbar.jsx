// Navbar.jsx — top menu. It changes with login state:
// guests see Register + the three login doors; a logged-in
// person sees his own panel link, his role badge and Logout.

import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { PANEL_PATH, useAuth } from "../auth";

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const close = () => setOpen(false);

  async function handleLogout() {
    await logout();
    close();
    navigate("/");
  }

  return (
    <nav className="navbar">
      <Link to="/" className="logo" onClick={close}>
        <span className="logo-mark">P</span> PanelSpace
      </Link>

      <button
        className="menu-toggle"
        onClick={() => setOpen(!open)}
        aria-label="Toggle navigation"
      >
        {open ? "✕" : "☰"}
      </button>

      <ul className={`nav-links ${open ? "active" : ""}`}>
        <li><NavLink to="/" onClick={close}>Home</NavLink></li>
        <li><NavLink to="/about" onClick={close}>About</NavLink></li>
        <li><NavLink to="/contact" onClick={close}>Contact</NavLink></li>

        {user ? (
          <>
            <li>
              <NavLink to={PANEL_PATH[user.role]} onClick={close}>
                My Panel
              </NavLink>
            </li>
            <li className="nav-user">
              <span className={`badge badge-${user.role}`}>{user.role}</span>
              <span>{user.username}</span>
            </li>
            <li>
              <button className="btn btn-small btn-outline" onClick={handleLogout}>
                Logout
              </button>
            </li>
          </>
        ) : (
          <>
            <li><NavLink to="/login" onClick={close}>User Login</NavLink></li>
            <li><NavLink to="/admin/login" onClick={close}>Admin</NavLink></li>
            <li>
              <NavLink to="/superadmin/login" onClick={close}>Superadmin</NavLink>
            </li>
            <li>
              <Link to="/register" className="btn btn-small" onClick={close}>
                Register
              </Link>
            </li>
          </>
        )}
      </ul>
    </nav>
  );
}

export default Navbar;
