// api.js — one place that talks to Django.
// Every page uses api() instead of writing fetch() again and again.
// It adds the login token automatically, so Django knows who we are.

// Same-origin "/api" everywhere:
// - Production: Django serves React + API on one domain.
// - Local dev: Vite proxies /api to Django on port 8000
//   (see vite.config.js), so no CORS or hard-coded host needed.
// VITE_API_BASE can override if the API ever lives elsewhere.
const BASE = import.meta.env.VITE_API_BASE || "/api";

export async function api(path, options = {}) {
  const token = localStorage.getItem("token");
  let response;
  try {
    response = await fetch(`${BASE}${path}`, {
      method: options.method || "GET",
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Token ${token}` } : {}),
      },
      body: options.body ? JSON.stringify(options.body) : undefined,
    });
  } catch {
    throw new Error(
      "Cannot connect to the server. If you are running locally, " +
        "is Django running on port 8000 and MySQL started in XAMPP?"
    );
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(
      Array.isArray(data.error)
        ? data.error.join(" ")
        : data.error || "Something went wrong."
    );
  }
  return data;
}
