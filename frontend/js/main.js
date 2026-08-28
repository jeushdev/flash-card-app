import { getToken } from "./api.js";
import { authView, appWorkspace, activeContextLabel, refreshIcons } from "./ui.js";
import { loadDecks } from "./decks.js";
import { loadProfile } from "./progress.js";
import { initializeCreationListeners } from "./creation.js";
import "./auth.js";
import "./review.js";
import { breadcrumbWorkspaceBtn } from "./ui.js";
import { returnToDashboard } from "./review.js";
import { showProfileView, showDashboard, isProfileOpen } from "./stats.js";

// Sidebar workspace nav
document.getElementById("nav-profile-btn")?.addEventListener("click", showProfileView);
document.getElementById("nav-dashboard-btn")?.addEventListener("click", showDashboard);

// Allow clicking "Workspace" to exit an active session or the profile view
if (breadcrumbWorkspaceBtn) {
  breadcrumbWorkspaceBtn.addEventListener("click", () => {
    if (isProfileOpen()) {
      showDashboard();
      return;
    }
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