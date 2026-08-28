export const authView = document.getElementById("auth-view");
export const appWorkspace = document.getElementById("app-workspace");
export const showLoginBtn = document.getElementById("show-login-btn");
export const showSignupBtn = document.getElementById("show-signup-btn");
export const loginForm = document.getElementById("login-form");
export const signupForm = document.getElementById("signup-form");
export const loginError = document.getElementById("login-error");
export const signupError = document.getElementById("signup-error");
export const logoutBtn = document.getElementById("logout-btn");

export const deckPicker = document.getElementById("deck-picker");
export const cardArea = document.getElementById("card-area");
export const doneView = document.getElementById("done-view");
export const deckList = document.getElementById("deck-list");
export const sidebarCoursesTree = document.getElementById("sidebar-courses-tree");
export const activeContextLabel = document.getElementById("active-context-label");
export const breadcrumbWorkspaceBtn = document.getElementById("breadcrumb-workspace-btn");


export const resumeModal = document.getElementById("resume-modal");
export const resumeContinueBtn = document.getElementById("resume-continue-btn");
export const resumeRestartBtn = document.getElementById("resume-restart-btn");

export const cardViewport = document.getElementById("card-viewport");
export const cardInner = document.getElementById("card-inner");
export const frontText = document.getElementById("front-text");
export const backText = document.getElementById("back-text");
export const ratingButtons = document.getElementById("rating-buttons");
export const queueCounter = document.getElementById("queue-counter");
export const exitBtn = document.getElementById("exit-btn");
export const doneExitBtn = document.getElementById("done-exit-btn");

export const toastContainer = document.getElementById("toast-container");

export const xpWidget = document.getElementById("xp-widget");
export const xpLevelLabel = document.getElementById("xp-level-label");
export const xpBarFill = document.getElementById("xp-bar-fill");
export const xpFlash = document.getElementById("xp-flash");
export const levelupToast = document.getElementById("levelup-toast");
export const doneSessionXp = document.getElementById("done-session-xp");

export function refreshIcons() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

export function updateBreadcrumbs(view, currentDeckName = null) {
  if (!activeContextLabel) return;

  if (view === "dashboard") {
    if (breadcrumbWorkspaceBtn) {
      breadcrumbWorkspaceBtn.classList.remove("cursor-pointer", "underline", "text-muted");
      breadcrumbWorkspaceBtn.classList.add("cursor-default", "text-neutral-200");
    }
    activeContextLabel.textContent = "Dashboard";
    activeContextLabel.classList.remove("text-neutral-200");
    activeContextLabel.classList.add("text-neutral-400");
  } else if (view === "study") {
    if (breadcrumbWorkspaceBtn) {
      breadcrumbWorkspaceBtn.classList.remove("cursor-default", "text-neutral-200");
      breadcrumbWorkspaceBtn.classList.add("cursor-pointer", "text-muted", "hover:text-white");
    }
    activeContextLabel.textContent = currentDeckName || "Active Session";
    activeContextLabel.classList.remove("text-neutral-400");
    activeContextLabel.classList.add("text-neutral-200");
  }
}