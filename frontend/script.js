let dueCards = [];
let totalCardsInSession = 0;
let examMode = false;
let currentDeckId = null;
let isFlipped = false;

// DOM Selectors
const deckPicker = document.getElementById("deck-picker");
const cardArea = document.getElementById("card-area");
const doneView = document.getElementById("done-view");
const deckList = document.getElementById("deck-list");
const cardViewport = document.getElementById("card-viewport");
const cardInner = document.getElementById("card-inner");
const frontText = document.getElementById("front-text");
const backText = document.getElementById("back-text");
const ratingButtons = document.getElementById("rating-buttons");
const queueCounter = document.getElementById("queue-counter");
const exitBtn = document.getElementById("exit-btn");
const doneExitBtn = document.getElementById("done-exit-btn");
const examToggle = document.getElementById("exam-mode-toggle");

// Initialize Lucide Icons
function refreshIcons() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

// 1. Deck Management
async function loadDecks() {
  try {
    const res = await fetch("/decks");
    if (!res.ok) throw new Error("Failed to load decks");
    const decks = await res.json();

    deckList.innerHTML = "";
    decks.forEach((deck) => {
      const button = document.createElement("button");
      button.className =
        "flex items-center justify-between p-4 bg-notion-card border border-notion-border rounded-lg hover:border-neutral-500 hover:bg-notion-hover transition-all text-left group";
      button.innerHTML = `
        <div class="flex items-center gap-3">
          <i data-lucide="book-open" class="w-4 h-4 text-neutral-500 group-hover:text-neutral-300 transition-colors"></i>
          <span class="text-sm font-medium text-neutral-200 group-hover:text-white">${deck.name}</span>
        </div>
        <i data-lucide="chevron-right" class="w-4 h-4 text-neutral-600 group-hover:text-neutral-400 transition-transform group-hover:translate-x-0.5"></i>
      `;
      button.addEventListener("click", () => selectDeck(deck.id));
      deckList.appendChild(button);
    });

    refreshIcons();
  } catch (err) {
    console.error(err);
    deckList.innerHTML = `<p class="text-xs text-red-400">Failed to connect to FastAPI backend.</p>`;
  }
}

async function selectDeck(deckId) {
  examMode = examToggle.checked;
  currentDeckId = deckId;

  deckPicker.classList.add("hidden");
  doneView.classList.add("hidden");
  cardArea.classList.remove("hidden");

  const url = examMode ? `/exam-cards/${deckId}` : `/due-cards/${deckId}`;
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error("Failed to fetch cards queue");
    dueCards = await res.json();
    totalCardsInSession = dueCards.length;
    showCurrentCard();
  } catch (err) {
    console.error(err);
    returnToDashboard();
  }
}

// 2. Card Visuals & Queue Logic
function showCurrentCard() {
  if (dueCards.length === 0) {
    cardArea.classList.add("hidden");
    doneView.classList.remove("hidden");
    refreshIcons();
    return;
  }

  // Reset flip state
  isFlipped = false;
  cardInner.classList.remove("rotate-y-180");
  ratingButtons.classList.add("opacity-0", "pointer-events-none");

  const card = dueCards[0];
  frontText.textContent = card.front;
  backText.textContent = card.back;

  // Update Progress Tracker
  const remaining = dueCards.length;
  queueCounter.textContent = examMode
    ? `${remaining} remaining (Exam)`
    : `${remaining} card${remaining > 1 ? "s" : ""} left`;
}

function flipCard() {
  if (dueCards.length === 0) return;
  isFlipped = !isFlipped;

  if (isFlipped) {
    cardInner.classList.add("rotate-y-180");
    ratingButtons.classList.remove("opacity-0", "pointer-events-none");
  } else {
    cardInner.classList.remove("rotate-y-180");
    ratingButtons.classList.add("opacity-0", "pointer-events-none");
  }
}

cardViewport.addEventListener("click", flipCard);

// 3. Rating Handlers
async function submitRating(rating) {
  if (!isFlipped || dueCards.length === 0) return;

  if (examMode) {
    const card = dueCards.shift();
    if (rating !== "Mastered") {
      dueCards.push(card); // Re-queue non-mastered cards
    }
    showCurrentCard();
  } else {
    const card = dueCards[0];
    try {
      await fetch(`/cards/${card.id}/rate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rating: rating }),
      });
    } catch (err) {
      console.error("Failed to post rating:", err);
    }
    dueCards.shift();
    showCurrentCard();
  }
}

document.querySelectorAll(".rate-btn").forEach((button) => {
  button.addEventListener("click", (e) => {
    e.stopPropagation();
    submitRating(button.dataset.rating);
  });
});

// 4. Keyboard Shortcuts
window.addEventListener("keydown", (e) => {
  if (cardArea.classList.contains("hidden")) return;

  if (e.code === "Space") {
    e.preventDefault();
    flipCard();
  } else if (isFlipped) {
    switch (e.key) {
      case "1":
        submitRating("Forgotten");
        break;
      case "2":
        submitRating("Okay");
        break;
      case "3":
        submitRating("Familiar");
        break;
      case "4":
        submitRating("Mastered");
        break;
    }
  }
});

// 5. Navigation
function returnToDashboard() {
  cardArea.classList.add("hidden");
  doneView.classList.add("hidden");
  deckPicker.classList.remove("hidden");
  refreshIcons();
}

exitBtn.addEventListener("click", returnToDashboard);
doneExitBtn.addEventListener("click", returnToDashboard);

// Bootstrap
loadDecks();