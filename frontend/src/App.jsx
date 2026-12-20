// App.jsx — the map of the whole website.
//
// Public:   /  /about  /contact  /register
// Logins:   /login            (user door)
//           /admin/login      (admin door)
//           /superadmin/login (superadmin door)
// Panels:   /user/dashboard
//           /admin/dashboard
//           /superadmin/dashboard
//
// Login and Dashboard are single components reused with a
// different role prop — that is the React way: write once,
// configure three times.

import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./auth";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import About from "./pages/About";
import Contact from "./pages/Contact";
import Dashboard from "./pages/Dashboard";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Navbar />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/about" element={<About />} />
          <Route path="/contact" element={<Contact />} />
          <Route path="/register" element={<Register />} />

          <Route path="/login" element={<Login portal="user" />} />
          <Route path="/admin/login" element={<Login portal="admin" />} />
          <Route
            path="/superadmin/login"
            element={<Login portal="superadmin" />}
          />

          <Route
            path="/user/dashboard"
            element={
              <ProtectedRoute role="user">
                <Dashboard role="user" />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/dashboard"
            element={
              <ProtectedRoute role="admin">
                <Dashboard role="admin" />
              </ProtectedRoute>
            }
          />
          <Route
            path="/superadmin/dashboard"
            element={
              <ProtectedRoute role="superadmin">
                <Dashboard role="superadmin" />
              </ProtectedRoute>
            }
          />
        </Routes>
        <footer className="footer">
          PanelSpace — React frontend · Django backend · MySQL database.
          Users manage themselves, admins manage users, superadmin
          manages everyone.
        </footer>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
