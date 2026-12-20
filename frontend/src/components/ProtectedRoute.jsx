// ProtectedRoute.jsx — guards a panel page.
// Not logged in -> go to that role's login page.
// Logged in with a different role -> go to YOUR OWN panel.
// (Real security is still in Django; this only guides the user.)

import { Navigate } from "react-router-dom";
import { LOGIN_PATH, PANEL_PATH, useAuth } from "../auth";

function ProtectedRoute({ role, children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to={LOGIN_PATH[role]} replace />;
  if (user.role !== role) return <Navigate to={PANEL_PATH[user.role]} replace />;
  return children;
}

export default ProtectedRoute;
