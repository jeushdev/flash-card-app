import { setToken, clearToken } from "./api.js";
import { authView, showLoginBtn, showSignupBtn, loginForm, signupForm, loginError, signupError, logoutBtn } from "./ui.js";
import { enterApp, showAuthView } from "./main.js";

showLoginBtn.addEventListener("click", () => {
  showLoginBtn.classList.add("bg-neutral-800", "text-neutral-100");
  showLoginBtn.classList.remove("text-notion-muted");
  showSignupBtn.classList.remove("bg-neutral-800", "text-neutral-100");
  showSignupBtn.classList.add("text-notion-muted");
  loginForm.classList.remove("hidden");
  signupForm.classList.add("hidden");
});

showSignupBtn.addEventListener("click", () => {
  showSignupBtn.classList.add("bg-neutral-800", "text-neutral-100");
  showSignupBtn.classList.remove("text-notion-muted");
  showLoginBtn.classList.remove("bg-neutral-800", "text-neutral-100");
  showLoginBtn.classList.add("text-notion-muted");
  signupForm.classList.remove("hidden");
  loginForm.classList.add("hidden");
});

loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  loginError.classList.add("hidden");
  const email = document.getElementById("login-email").value;
  const password = document.getElementById("login-password").value;
  try {
    const res = await fetch("/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) throw new Error("Invalid email or password");
    const data = await res.json();
    setToken(data.access_token);
    enterApp();
  } catch (err) {
    loginError.textContent = err.message;
    loginError.classList.remove("hidden");
  }
});

signupForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  signupError.classList.add("hidden");
  const email = document.getElementById("signup-email").value;
  const username = document.getElementById("signup-username").value;
  const name = document.getElementById("signup-name").value;
  const password = document.getElementById("signup-password").value;
  try {
    const res = await fetch("/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, username, name, password }),
    });
    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.detail || "Signup failed");
    }
    const loginRes = await fetch("/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const loginData = await loginRes.json();
    setToken(loginData.access_token);
    enterApp();
  } catch (err) {
    signupError.textContent = err.message;
    signupError.classList.remove("hidden");
  }
});

logoutBtn.addEventListener("click", () => {
  clearToken();
  showAuthView();
});