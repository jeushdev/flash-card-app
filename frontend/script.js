let dueCards = [];
let examMode = false;
let currentDeckId = null;

// Grab elements once, reuse them
const frontText = document.getElementById("front-text");
const backText = document.getElementById("back-text");
const revealBtn = document.getElementById("reveal-btn");
const ratingButtons = document.getElementById("rating-buttons");
const doneText = document.getElementById("done-text");

function selectDeck(deckId) {
  examMode = document.getElementById("exam-mode-toggle").checked;
  document.getElementById("deck-picker").style.display = "none";
  document.getElementById("card-area").style.display = "block";

  if (deckId === currentDeckId) {
    showCurrentCard(); // resume — dueCards already has the remaining queue
  } else {
    currentDeckId = deckId;
    loadDueCards(deckId, examMode);
  }
}

document.getElementById("exit-btn").addEventListener("click", () => {
  document.getElementById("card-area").style.display = "none";
  document.getElementById("deck-picker").style.display = "block";
});

async function loadDecks() {
  const response = await fetch("/decks");
  const decks = await response.json();

  const deckList = document.getElementById("deck-list");

  decks.forEach(deck => {
    const button = document.createElement("button");
    button.textContent = deck.name;
    button.addEventListener("click", () => selectDeck(deck.id));
    deckList.appendChild(button);
  });
}

function selectDeck(deckId) {
  examMode = document.getElementById("exam-mode-toggle").checked;
  document.getElementById("deck-picker").style.display = "none";
  document.getElementById("card-area").style.display = "block";
  loadDueCards(deckId, examMode);
}

async function loadDueCards(deckId, examMode) {
  const url = examMode ? `/exam-cards/${deckId}` : `/due-cards/${deckId}`;
  const response = await fetch(url);
  dueCards = await response.json();
  currentIndex = 0;
  showCurrentCard();
}

function showCurrentCard() {
  if (dueCards.length === 0) {
    document.getElementById("card-area").style.display = "none";
    doneText.style.display = "block";
    return;
  }

  const card = dueCards[0];
  frontText.textContent = card.front;
  backText.textContent = card.back;
  backText.style.display = "none";
  ratingButtons.style.display = "none";
  revealBtn.style.display = "inline";
}

revealBtn.addEventListener("click", () => {
  backText.style.display = "block";
  ratingButtons.style.display = "block";
  revealBtn.style.display = "none";
});

// Every rating button, when clicked, POSTs to your rating endpoint
document.querySelectorAll(".rate-btn").forEach(button => {
  button.addEventListener("click", async () => {
    const rating = button.dataset.rating;

    if (examMode) {
      const card = dueCards.shift(); // remove current card from front
      if (rating !== "Mastered") {
        dueCards.push(card); // send it to the back if not mastered
      }
      showCurrentCard();
    } else {
      const card = dueCards[0];
      await fetch(`/cards/${card.id}/rate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rating: rating })
      });
      dueCards.shift();
      showCurrentCard();
    }
  });
});

loadDecks();