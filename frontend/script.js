let dueCards = [];
let currentIndex = 0;

// Grab elements once, reuse them
const frontText = document.getElementById("front-text");
const backText = document.getElementById("back-text");
const revealBtn = document.getElementById("reveal-btn");
const ratingButtons = document.getElementById("rating-buttons");
const doneText = document.getElementById("done-text");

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
  document.getElementById("deck-picker").style.display = "none";
  document.getElementById("card-area").style.display = "block";
  loadDueCards(deckId);
}

// Fetch the due cards from your FastAPI endpoint when the page loads
async function loadDueCards(deckId) {
  const response = await fetch(`/due-cards/${deckId}`);
  dueCards = await response.json();
  currentIndex = 0;
  showCurrentCard();
}

function showCurrentCard() {
  if (currentIndex >= dueCards.length) {
    document.getElementById("card-area").style.display = "none";
    doneText.style.display = "block";
    return;
  }

  const card = dueCards[currentIndex];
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
    const card = dueCards[currentIndex];
    const rating = button.dataset.rating;

    await fetch(`/cards/${card.id}/rate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rating: rating })
    });

    currentIndex++;
    showCurrentCard();
  });
});

loadDecks();