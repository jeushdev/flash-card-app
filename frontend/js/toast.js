import { toastContainer } from "./ui.js";

// Minimal transient notification. `type` is "info" (default) or "error".
// Styling mirrors #levelup-toast: a bordered pill that fades via an
// opacity transition and auto-dismisses.
export function showToast(message, type = "info") {
  if (!toastContainer) return;

  const accent =
    type === "error"
      ? "border-red-500/40 text-red-300"
      : "border-border text-neutral-200";

  const toast = document.createElement("div");
  toast.className =
    `px-4 py-2 bg-card border ${accent} rounded-lg text-sm font-mono ` +
    "shadow-2xl opacity-0 transition-opacity duration-300 pointer-events-auto";
  toast.textContent = message;
  toastContainer.appendChild(toast);

  requestAnimationFrame(() => toast.classList.remove("opacity-0"));

  setTimeout(() => {
    toast.classList.add("opacity-0");
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}
