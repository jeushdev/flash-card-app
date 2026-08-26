import { authFetch } from "./api.js";
import { state } from "./state.js";
import { 
  deckList, 
  sidebarCoursesTree, 
  activeContextLabel,
  resumeModal, 
  resumeContinueBtn, 
  resumeRestartBtn, 
  examToggle, 
  refreshIcons 
} from "./ui.js";
import { openCardArea } from "./review.js";
import { openCardModal } from "./creation.js";
import { updateBreadcrumbs } from "./ui.js";

export async function loadDecks() {
  try {
    const [decksRes, coursesRes] = await Promise.all([
      authFetch("/decks"),
      authFetch("/courses")
    ]);

    const decks = await decksRes.json();
    const courses = await coursesRes.json();

    // Build course mapping lookup table
    const courseMap = {};
    courses.forEach((c) => {
      courseMap[c.id] = c.name;
    });

    // Group decks by resolved course name
    const grouped = decks.reduce((acc, deck) => {
      const courseName = deck.course_id && courseMap[deck.course_id]
        ? courseMap[deck.course_id]
        : "Unassigned Decks";
      if (!acc[courseName]) acc[courseName] = [];
      acc[courseName].push(deck);
      return acc;
    }, {});

    renderSidebarTree(grouped);
    renderDashboardGrid(grouped);
    populateBulkImportDropdown(decks, courseMap);
  } catch (err) {
    console.error("Failed to load decks & courses:", err);
  }
}



function renderSidebarTree(grouped) {
  sidebarCoursesTree.innerHTML = "";
  if (Object.keys(grouped).length === 0) {
    sidebarCoursesTree.innerHTML = `<p class="text-xs text-muted px-2">No collections yet.</p>`;
    return;
  }

  Object.entries(grouped).forEach(([courseName, courseDecks]) => {
    const group = document.createElement("div");
    group.className = "space-y-1";

    const header = document.createElement("div");
    header.className = "flex items-center gap-1.5 px-2 py-1 text-xs font-medium text-neutral-400";
    header.innerHTML = `<i data-lucide="book" class="w-3 h-3 text-neutral-500"></i><span class="truncate">${courseName}</span>`;
    group.appendChild(header);

    courseDecks.forEach((deck) => {
      const btn = document.createElement("button");
      btn.className = "w-full flex items-center justify-between px-2.5 py-1.5 text-xs text-neutral-300 hover:text-white hover:bg-card rounded-md transition-colors text-left group";
      btn.innerHTML = `
        <span class="truncate">${deck.name}</span>
        <i data-lucide="chevron-right" class="w-3 h-3 text-muted group-hover:text-neutral-300 opacity-0 group-hover:opacity-100 transition-all"></i>
      `;
      btn.addEventListener("click", () => selectDeck(deck.id, deck.name));
      group.appendChild(btn);
    });

    sidebarCoursesTree.appendChild(group);
  });

  refreshIcons();
}

function renderDashboardGrid(grouped) {
  deckList.innerHTML = "";
  if (Object.keys(grouped).length === 0) {
    deckList.innerHTML = `<p class="text-xs text-muted">No decks yet — create one above to get started.</p>`;
    return;
  }

  Object.entries(grouped).forEach(([courseName, courseDecks]) => {
    const section = document.createElement("div");
    section.className = "space-y-3";

    section.innerHTML = `
      <div class="flex items-center gap-2 border-b border-border pb-2">
        <i data-lucide="folder" class="w-4 h-4 text-neutral-400"></i>
        <h2 class="text-sm font-semibold text-neutral-200 tracking-tight">${courseName}</h2>
        <span class="text-[10px] font-mono px-2 py-0.5 bg-card border border-border rounded text-muted">${courseDecks.length} deck${courseDecks.length > 1 ? 's' : ''}</span>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3"></div>
    `;

    const grid = section.querySelector("div.grid");

    courseDecks.forEach((deck) => {
      const card = document.createElement("div");
      card.className = "p-4 bg-card border border-border rounded-xl hover:border-neutral-500 hover:bg-hover transition-all cursor-pointer flex flex-col justify-between group h-28";
      card.innerHTML = `
        <div class="flex items-start justify-between">
          <span class="text-sm font-medium text-neutral-200 group-hover:text-white leading-tight line-clamp-2">${deck.name}</span>
          <span class="text-[10px] text-muted font-mono">${deck.due_count} due</span>
          <div class="flex items-center gap-1.5 shrink-0 ml-2">
            <span class="add-card-btn p-1 rounded hover:bg-neutral-700 text-neutral-500 hover:text-neutral-200" title="Add flashcard">
              <i data-lucide="plus" class="w-3.5 h-3.5"></i>
            </span>
            <i data-lucide="arrow-up-right" class="w-3.5 h-3.5 text-muted group-hover:text-neutral-200 transition-colors"></i>
          </div>
        </div>
        <div class="flex items-center gap-2 text-[10px] font-mono text-muted">
          <span>Active Deck</span>
        </div>
      `;

      card.querySelector(".add-card-btn").addEventListener("click", (e) => {
        e.stopPropagation();
        openCardModal(deck.id, deck.name);
      });

      card.addEventListener("click", () => selectDeck(deck.id, deck.name));
      grid.appendChild(card);
    });

    deckList.appendChild(section);
  });

  refreshIcons();
}

function populateBulkImportDropdown(decks, courseMap) {
  const bulkSelect = document.getElementById("bulk-deck-select");
  if (!bulkSelect) return;
  bulkSelect.innerHTML = decks
    .map((d) => {
      const course = d.course_id && courseMap[d.course_id] ? courseMap[d.course_id] : "Unassigned";
      return `<option value="${d.id}">${d.name} (${course})</option>`;
    })
    .join("");
}

export async function selectDeck(deckId, deckName = "Flashcard Session") {
  state.examMode = examToggle.checked;
  state.currentDeckId = deckId;
  state.examSessionId = null;

  // Set active breadcrumb trail in memory
  updateBreadcrumbs("study", deckName);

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
  const res = await authFetch(`/exam-sessions/${state.currentDeckId}/resume`, { method: "POST" });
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