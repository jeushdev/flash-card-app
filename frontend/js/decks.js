import { authFetch } from "./api.js";
import { state } from "./state.js";
import { deckList, resumeModal, resumeContinueBtn, resumeRestartBtn, examToggle, refreshIcons } from "./ui.js";
import { openCardArea } from "./review.js";
import { openCardModal } from "./creation.js";

export async function loadDecks() {
  try {
    const res = await authFetch("/decks");
    const decks = await res.json();
    deckList.innerHTML = "";
    if (decks.length === 0) {
      deckList.innerHTML = `<p class="text-xs text-notion-muted">No decks yet — create one to get started.</p>`;
      return;
    }
    decks.forEach((deck) => {
      const button = document.createElement("button");
      button.className =
        "flex items-center justify-between p-4 bg-notion-card border border-notion-border rounded-lg hover:border-neutral-500 hover:bg-notion-hover transition-all text-left group";
        button.innerHTML = `
        <div class="flex items-center gap-3">
            <i data-lucide="book-open" class="w-4 h-4 text-neutral-500 group-hover:text-neutral-300 transition-colors"></i>
            <span class="text-sm font-medium text-neutral-200 group-hover:text-white">${deck.name}</span>
        </div>
        <div class="flex items-center gap-2">
            <span class="add-card-btn p-1 rounded hover:bg-neutral-700 text-neutral-500 hover:text-neutral-200" title="Add card">
            <i data-lucide="plus" class="w-3.5 h-3.5"></i>
            </span>
            <i data-lucide="chevron-right" class="w-4 h-4 text-neutral-600 group-hover:text-neutral-400 transition-transform group-hover:translate-x-0.5"></i>
        </div>
        `;
        button.querySelector(".add-card-btn").addEventListener("click", (e) => {
        e.stopPropagation(); // don't trigger selectDeck() when clicking the + icon
        openCardModal(deck.id, deck.name);
        });
      button.addEventListener("click", () => selectDeck(deck.id));
      deckList.appendChild(button);
    });
    refreshIcons();
  } catch (err) {
    console.error(err);
  }
}

export async function selectDeck(deckId) {
  state.examMode = examToggle.checked;
  state.currentDeckId = deckId;
  state.examSessionId = null;

  if (state.examMode) {
    const statusRes = await authFetch(`/exam-sessions/${deckId}/status`);
    const statusData = await statusRes.json();
    if (statusData.has_active_session) {
      resumeModal.classList.remove("hidden");
      return;
    }
    await startExamSession(deckId);
  } else {
    await enterNormalReview(deckId);
  }
}

resumeContinueBtn.addEventListener("click", async () => {
  resumeModal.classList.add("hidden");
  const res = await authFetch(`/exam-sessions/${state.currentDeckId}/resume`);
  const data = await res.json();
  state.examSessionId = data.session_id;
  state.dueCards = data.cards;
  openCardArea();
});

resumeRestartBtn.addEventListener("click", async () => {
  resumeModal.classList.add("hidden");
  await startExamSession(state.currentDeckId);
});

async function startExamSession(deckId) {
  const res = await authFetch(`/exam-sessions/${deckId}/start`, { method: "POST" });
  const data = await res.json();
  state.examSessionId = data.session_id;
  state.dueCards = data.cards;
  openCardArea();
}

async function enterNormalReview(deckId) {
  const res = await authFetch(`/due-cards/${deckId}`);
  state.dueCards = await res.json();
  openCardArea();
}