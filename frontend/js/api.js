export function getToken() {
  return localStorage.getItem("access_token");
}
export function setToken(token) {
  localStorage.setItem("access_token", token);
}
export function clearToken() {
  localStorage.removeItem("access_token");
}

// Fires a browser-wide event on 401 instead of importing main.js directly —
// avoids a circular import between api.js and main.js.
export async function authFetch(url, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}), Authorization: `Bearer ${token}` };
  const res = await fetch(url, { ...options, headers });
  if (res.status === 401) {
    clearToken();
    window.dispatchEvent(new Event("session-expired"));
    throw new Error("Session expired");
  }
  return res;
}