import { getToken } from "./api.js";
import { authView, appWorkspace, activeContextLabel, refreshIcons } from "./ui.js";
import { loadDecks } from "./decks.js";
import { loadProfile } from "./progress.js";
import { initializeCreationListeners } from "./creation.js";
import "./auth.js";
import "./review.js";
import { breadcrumbWorkspaceBtn } from "./ui.js";
import { returnToDashboard } from "./review.js";

// Allow clicking "Workspace" to exit active card study session
if (breadcrumbWorkspaceBtn) {
  breadcrumbWorkspaceBtn.addEventListener("click", () => {
    const isStudying = !document.getElementById("card-area").classList.contains("hidden");
    const isDone = !document.getElementById("done-view").classList.contains("hidden");

    if (isStudying || isDone) {
      returnToDashboard();
    }
  });
}

export function showAuthView() {
  authView.classList.remove("hidden");
  appWorkspace.classList.add("hidden");
  refreshIcons();
}

export function enterApp() {
  authView.classList.add("hidden");
  appWorkspace.classList.remove("hidden");
  activeContextLabel.textContent = "Dashboard";
  loadDecks();
  loadProfile();
  refreshIcons();
}

window.addEventListener("session-expired", showAuthView);

// Initialize Module Listeners
initializeCreationListeners();

// Collapsible Sidebar Toggle
const sidebar = document.getElementById("app-sidebar");
document.getElementById("sidebar-toggle-btn").addEventListener("click", () => {
  sidebar.classList.toggle("-ml-64");
});

if (getToken()) {
  enterApp();
} else {
  showAuthView();
}