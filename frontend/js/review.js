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
  doneSessionXp,
  refreshIcons
} from "./ui.js";
import { updateBreadcrumbs } from "./ui.js";
import { loadDecks } from "./decks.js";
import {
  applyProgress,
  updateXpWidget,
  flashXpGain,
  celebrateLevelUp,
  loadProfile,
} from "./progress.js";
import { showToast } from "./toast.js";

export function returnToDashboard() {
  cardArea.classList.add("hidden");
  doneView.classList.add("hidden");
  deckPicker.classList.remove("hidden");

  // Reset the breadcrumb text back to Dashboard
  updateBreadcrumbs("dashboard");

  // Only refetch if a rating actually changed something this session
  if (state.sessionDirty) {
    loadDecks();      // deck mastery may have changed
    loadProfile();    // player XP / level may have changed
    state.sessionDirty = false;
  }
  refreshIcons();
}

exitBtn.addEventListener("click", returnToDashboard);
doneExitBtn.addEventListener("click", returnToDashboard);

export function openCardArea() {
  deckPicker.classList.add("hidden");
  doneView.classList.add("hidden");
  document.getElementById("profile-view")?.classList.add("hidden");
  cardArea.classList.remove("hidden");
  showCurrentCard();
}

export function showCurrentCard() {
  if (state.dueCards.length === 0) {
    cardArea.classList.add("hidden");
    doneView.classList.remove("hidden");
    if (doneSessionXp) {
      doneSessionXp.textContent = state.sessionXp ? `+${state.sessionXp} XP this session` : "";
    }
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

// Fade the card out, swap in the next one, fade back — keeps the transition
// between cards from snapping (and hides the flip-back mid-rotation).
function advanceToNextCard() {
  cardViewport.classList.add("card-swapping");
  setTimeout(() => {
    showCurrentCard();
    // Drop the fade class on the next tick so the fade-back transition runs.
    setTimeout(() => cardViewport.classList.remove("card-swapping"), 20);
  }, 120);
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

// Background rating requests are chained so they reach the server in the
// same order the user rated — the exam endpoint mutates server-side queue
// state, so out-of-order delivery would desync `remaining` / XP.
let ratingChain = Promise.resolve();

function queueSend(task) {
  ratingChain = ratingChain.then(task).catch((err) => {
    console.error("Rating send failed unexpectedly:", err);
  });
}

function handleExamRatingSuccess(data) {
  if (typeof data.xp !== "number") return;
  const prevLevel = state.level;
  applyProgress(data);
  state.sessionXp += data.xp_awarded || 0;
  state.sessionDirty = true;
  updateXpWidget();
  flashXpGain(data.xp_awarded);
  if (data.level > prevLevel) celebrateLevelUp(data.level);

  // The session may already be on the done view if this was the last card's
  // response landing late — keep its XP line in sync.
  if (doneSessionXp && !doneView.classList.contains("hidden")) {
    doneSessionXp.textContent = state.sessionXp ? `+${state.sessionXp} XP this session` : "";
  }
}

function requeueFailedCard(card) {
  if (state.dueCards.includes(card)) return;
  state.dueCards.push(card);
  // If the user had already reached the done view, bring the card back up.
  if (!doneView.classList.contains("hidden")) {
    doneView.classList.add("hidden");
    cardArea.classList.remove("hidden");
    showCurrentCard();
  } else if (state.dueCards.length === 1) {
    showCurrentCard();
  } else {
    // Session still in progress: just fix the visible count.
    queueCounter.textContent = `${state.dueCards.length} remaining (Exam)`;
  }
}

export function submitRating(rating) {
  if (!state.isFlipped || state.dueCards.length === 0) return;
  const card = state.dueCards[0];

  // Advance the UI immediately — do not wait on the network.
  state.isFlipped = false;
  ratingButtons.classList.add("opacity-0", "pointer-events-none");
  state.dueCards.shift();
  if (state.examMode && rating !== "Mastered") state.dueCards.push(card);
  advanceToNextCard();

  if (state.examMode) {
    queueSend(async () => {
      let res;
      try {
        res = await authFetch(`/exam-sessions/${state.examSessionId}/rate`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ card_id: card.id, rating: rating }),
        });
      } catch (err) {
        showToast("Couldn't save that rating — it'll come back around", "error");
        if (rating === "Mastered") requeueFailedCard(card);
        return;
      }
      if (!res.ok) {
        showToast("Couldn't save that rating — it'll come back around", "error");
        if (rating === "Mastered") requeueFailedCard(card);
        return;
      }
      handleExamRatingSuccess(await res.json());
    });
  } else {
    queueSend(async () => {
      try {
        const res = await authFetch(`/cards/${card.id}/rate`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ rating: rating }),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
      } catch (err) {
        showToast("Couldn't save that rating", "error");
      }
    });
  }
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