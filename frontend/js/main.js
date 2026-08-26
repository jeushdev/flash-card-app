import { getToken } from "./api.js";
import { authView, deckPicker, cardArea, doneView, userGreeting, logoutBtn } from "./ui.js";
import { loadDecks } from "./decks.js";
import "./auth.js";
import "./review.js";
import "./creation.js";

export function showAuthView() {
  authView.classList.remove("hidden");
  deckPicker.classList.add("hidden");
  cardArea.classList.add("hidden");
  doneView.classList.add("hidden");
  userGreeting.classList.add("hidden");
  logoutBtn.classList.add("hidden");
}

export function enterApp() {
  authView.classList.add("hidden");
  deckPicker.classList.remove("hidden");
  logoutBtn.classList.remove("hidden");
  loadDecks();
}

window.addEventListener("session-expired", showAuthView);

if (getToken()) {
  enterApp();
} else {
  showAuthView();
}