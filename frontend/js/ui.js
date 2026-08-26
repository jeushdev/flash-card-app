export const authView = document.getElementById("auth-view");
export const showLoginBtn = document.getElementById("show-login-btn");
export const showSignupBtn = document.getElementById("show-signup-btn");
export const loginForm = document.getElementById("login-form");
export const signupForm = document.getElementById("signup-form");
export const loginError = document.getElementById("login-error");
export const signupError = document.getElementById("signup-error");
export const userGreeting = document.getElementById("user-greeting");
export const logoutBtn = document.getElementById("logout-btn");

export const deckPicker = document.getElementById("deck-picker");
export const cardArea = document.getElementById("card-area");
export const doneView = document.getElementById("done-view");
export const deckList = document.getElementById("deck-list");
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
export const examToggle = document.getElementById("exam-mode-toggle");

export function refreshIcons() {
  if (window.lucide) window.lucide.createIcons();
}