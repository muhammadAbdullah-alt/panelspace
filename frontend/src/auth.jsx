// auth.jsx — remembers who is logged in, for the whole app.
// The token + user are kept in localStorage so a page refresh
// does not log you out. Any component can call useAuth().

import { createContext, useContext, useEffect, useState } from "react";
import { api } from "./api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("user"));
    } catch {
      return null;
    }
  });

  // On first load, confirm the saved token still works and
  // refresh the user details (role may have been changed).
  useEffect(() => {
    if (!localStorage.getItem("token")) return;
    api("/me/")
      .then((fresh) => {
        setUser(fresh);
        localStorage.setItem("user", JSON.stringify(fresh));
      })
      .catch(() => {
        localStorage.removeItem("token");
        localStorage.removeItem("user");
        setUser(null);
      });
  }, []);

  function saveLogin(data) {
    localStorage.setItem("token", data.token);
    localStorage.setItem("user", JSON.stringify(data.user));
    setUser(data.user);
  }

  function updateUser(fresh) {
    localStorage.setItem("user", JSON.stringify(fresh));
    setUser(fresh);
  }

  async function logout() {
    try {
      await api("/logout/", { method: "POST" });
    } catch {
      // Token may already be gone — clear locally either way.
    }
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, saveLogin, updateUser, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}

// Where each role goes after login.
export const PANEL_PATH = {
  user: "/user/dashboard",
  admin: "/admin/dashboard",
  superadmin: "/superadmin/dashboard",
};

export const LOGIN_PATH = {
  user: "/login",
  admin: "/admin/login",
  superadmin: "/superadmin/login",
};
