import { authFetch } from "./api.js";
import { state } from "./state.js";
import { 
  deckPicker, 
  cardArea, 
  doneView, 
  cardViewport, 
  cardInner, 
  frontText, 
  backText, 
  ratingButtons, 
  queueCounter, 
  exitBtn, 
  doneExitBtn, 
  refreshIcons 
} from "./ui.js";
import { updateBreadcrumbs } from "./ui.js";

export function returnToDashboard() {
  cardArea.classList.add("hidden");
  doneView.classList.add("hidden");
  deckPicker.classList.remove("hidden");
  
  // Reset the breadcrumb text back to Dashboard
  updateBreadcrumbs("dashboard");
  refreshIcons();
}

exitBtn.addEventListener("click", returnToDashboard);
doneExitBtn.addEventListener("click", returnToDashboard);

export function openCardArea() {
  deckPicker.classList.add("hidden");
  doneView.classList.add("hidden");
  cardArea.classList.remove("hidden");
  showCurrentCard();
}

export function showCurrentCard() {
  if (state.dueCards.length === 0) {
    cardArea.classList.add("hidden");
    doneView.classList.remove("hidden");
    refreshIcons();
    return;
  }
  state.isFlipped = false;
  cardInner.classList.remove("rotate-y-180");
  ratingButtons.classList.add("opacity-0", "pointer-events-none");

  const card = state.dueCards[0];
  frontText.textContent = card.front;
  backText.textContent = card.back;

  const remaining = state.dueCards.length;
  queueCounter.textContent = state.examMode
    ? `${remaining} remaining (Exam)`
    : `${remaining} card${remaining > 1 ? "s" : ""} left`;
}

export function flipCard() {
  if (state.dueCards.length === 0) return;
  state.isFlipped = !state.isFlipped;
  if (state.isFlipped) {
    cardInner.classList.add("rotate-y-180");
    ratingButtons.classList.remove("opacity-0", "pointer-events-none");
  } else {
    cardInner.classList.remove("rotate-y-180");
    ratingButtons.classList.add("opacity-0", "pointer-events-none");
  }
}

cardViewport.addEventListener("click", flipCard);

export async function submitRating(rating) {
  if (!state.isFlipped || state.dueCards.length === 0) return;
  const card = state.dueCards[0];

  if (state.examMode) {
    try {
      const res = await authFetch(`/exam-sessions/${state.examSessionId}/rate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ card_id: card.id, rating: rating }),
      });
      const data = await res.json();
      if (typeof data.xp === "number") {
        state.xp = data.xp;
        state.level = data.level;
        state.lastXpAwarded = data.xp_awarded;
      }
    } catch (err) {
      console.error("Failed to post exam rating:", err);
    }
    state.dueCards.shift();
    if (rating !== "Mastered") state.dueCards.push(card);
  } else {
    try {
      await authFetch(`/cards/${card.id}/rate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rating: rating }),
      });
    } catch (err) {
      console.error("Failed to post rating:", err);
    }
    state.dueCards.shift();
  }
  showCurrentCard();
}

document.querySelectorAll(".rate-btn").forEach((button) => {
  button.addEventListener("click", (e) => {
    e.stopPropagation();
    submitRating(button.dataset.rating);
  });
});

window.addEventListener("keydown", (e) => {
  if (cardArea.classList.contains("hidden")) return;
  if (e.code === "Space") {
    e.preventDefault();
    flipCard();
  } else if (state.isFlipped) {
    switch (e.key) {
      case "1": submitRating("Forgotten"); break;
      case "2": submitRating("Okay"); break;
      case "3": submitRating("Familiar"); break;
      case "4": submitRating("Mastered"); break;
    }
  }
});

exitBtn.addEventListener("click", returnToDashboard);
doneExitBtn.addEventListener("click", returnToDashboard);