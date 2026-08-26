import { authFetch } from "./api.js";
import { state } from "./state.js";
import { 
  deckList, 
  sidebarCoursesTree, 
  resumeModal, 
  resumeContinueBtn, 
  resumeRestartBtn, 
  refreshIcons 
} from "./ui.js";
import { openCardArea } from "./review.js";
import { openCardModal, openDeckModal, openCourseModal } from "./creation.js";
import { updateBreadcrumbs } from "./ui.js";
import { getBorderClass, getDotClass } from "./colors.js";


export async function loadDecks() {
  try {
    const [decksRes, coursesRes] = await Promise.all([
      authFetch("/decks"),
      authFetch("/courses")
    ]);

    const decks = await decksRes.json();
    const courses = await coursesRes.json();

    const courseMap = {};
    courses.forEach((c) => { courseMap[c.id] = c.name; });

    // Seed a group for every course up front, even ones with zero decks
    const grouped = {};
    courses.forEach((course) => {
      grouped[course.id] = {
        courseId: course.id,
        courseName: course.name,
        courseColor: course.color || "gray",
        decks: [],
      };
    });

    // Now bucket each deck into its course's group (or "unassigned")
    decks.forEach((deck) => {
      const key = deck.course_id ?? "unassigned";
      if (!grouped[key]) {
        grouped[key] = {
          courseId: deck.course_id, // null for unassigned
          courseName: deck.course_id ? (courseMap[deck.course_id] || "Unknown Course") : "Unassigned Decks",
          courseColor: deck.course_color || "gray",
          decks: [],
        };
      }
      grouped[key].decks.push(deck);
    });

    renderSidebarTree(grouped);
    renderDashboardGrid(grouped);
    populateBulkImportDropdown(decks, courseMap);
  } catch (err) {
    console.error("Failed to load decks & courses:", err);
  }
}

function renderSidebarTree(grouped) {
  sidebarCoursesTree.innerHTML = "";
  const groups = Object.values(grouped);
  if (groups.length === 0) {
    sidebarCoursesTree.innerHTML = `<p class="text-xs text-muted px-2">No collections yet.</p>`;
    return;
  }

  groups.forEach((group) => {
    const wrapper = document.createElement("div");
    wrapper.className = "space-y-1";

    const header = document.createElement("div");
    header.className = "flex items-center gap-1.5 px-2 py-1 text-xs font-medium text-neutral-400 cursor-pointer";
    header.innerHTML = `
      <i data-lucide="chevron-down" class="w-3 h-3 text-neutral-500 transition-transform toggle-chevron"></i>
      <span class="w-1.5 h-1.5 rounded-full ${getDotClass(group.courseColor)} shrink-0"></span>
      <span class="truncate">${group.courseName}</span>
    `;
    wrapper.appendChild(header);

    const deckContainer = document.createElement("div");
    deckContainer.className = "space-y-1 toggle-content";

    group.decks.forEach((deck) => {
      const btn = document.createElement("button");
      btn.className = "w-full flex items-center justify-between px-2.5 py-1.5 text-xs text-neutral-300 hover:text-white hover:bg-card rounded-md transition-colors text-left group";
      btn.innerHTML = `
        <span class="truncate">${deck.name}</span>
        <i data-lucide="chevron-right" class="w-3 h-3 text-muted group-hover:text-neutral-300 opacity-0 group-hover:opacity-100 transition-all"></i>
      `;
      btn.addEventListener("click", () => selectDeck(deck.id, deck.name));
      deckContainer.appendChild(btn);
    });

    wrapper.appendChild(deckContainer);

    const chevron = header.querySelector(".toggle-chevron");
    header.addEventListener("click", () => {
      deckContainer.classList.toggle("hidden");
      chevron.classList.toggle("-rotate-90");
    });

    sidebarCoursesTree.appendChild(wrapper);
  });

  refreshIcons();
}

function renderDashboardGrid(grouped) {
  deckList.innerHTML = "";
  const groups = Object.values(grouped);
  if (groups.length === 0) {
    deckList.innerHTML = `<p class="text-xs text-muted">No decks yet — create one above to get started.</p>`;
    return;
  }

  groups.forEach((group) => {
    const section = document.createElement("div");
    section.className = "space-y-3";

    const courseActions = group.courseId
      ? `
        <div class="flex items-center gap-1 ml-auto">
          <span class="edit-course-btn p-1 rounded hover:bg-card text-muted hover:text-neutral-200 cursor-pointer" title="Rename course">
            <i data-lucide="pencil" class="w-3 h-3"></i>
          </span>
          <span class="delete-course-btn p-1 rounded hover:bg-red-500/10 text-muted hover:text-red-400 cursor-pointer" title="Delete course">
            <i data-lucide="trash-2" class="w-3 h-3"></i>
          </span>
        </div>
      `
      : `<div class="ml-auto"></div>`;

    section.innerHTML = `
      <div class="flex items-center gap-2 border-b border-border pb-2 cursor-pointer toggle-section-header">
        <i data-lucide="chevron-down" class="w-3.5 h-3.5 text-muted transition-transform toggle-chevron"></i>
        <span class="w-2 h-2 rounded-full ${getDotClass(group.courseColor)} shrink-0"></span>
        <h2 class="text-sm font-semibold text-neutral-200 tracking-tight">${group.courseName}</h2>
        <span class="text-[10px] font-mono px-2 py-0.5 bg-card border border-border rounded text-muted">${group.decks.length} deck${group.decks.length !== 1 ? 's' : ''}</span>
        ${courseActions}
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 toggle-content"></div>
    `;

    const header = section.querySelector(".toggle-section-header");
    const content = section.querySelector(".toggle-content");
    const chevron = section.querySelector(".toggle-chevron");

    header.addEventListener("click", (e) => {
      // Don't toggle if the click was actually on the edit/delete icons
      if (e.target.closest(".edit-course-btn") || e.target.closest(".delete-course-btn")) return;
      content.classList.toggle("hidden");
      chevron.classList.toggle("-rotate-90");
    });

    if (group.courseId) {
      section.querySelector(".edit-course-btn").addEventListener("click", (e) => {
        e.stopPropagation();
        openCourseModal({ id: group.courseId, name: group.courseName, color: group.courseColor });
      });
      section.querySelector(".delete-course-btn").addEventListener("click", async (e) => {
        e.stopPropagation();
        if (!confirm(`Delete course "${group.courseName}"? Its decks will remain, unlinked.`)) return;
        await authFetch(`/courses/${group.courseId}`, { method: "DELETE" });
        loadDecks();
      });
    }

    const grid = content; // renamed for clarity below, same element

    group.decks.forEach((deck) => {
      const card = document.createElement("div");
      card.className = `p-4 bg-card border border-border border-l-4 ${getBorderClass(deck.course_color)} rounded-xl hover:border-neutral-500 hover:bg-hover transition-all cursor-pointer flex flex-col justify-between group h-28`;
      card.innerHTML = `
        <div class="flex items-start justify-between">
          <span class="text-sm font-medium text-neutral-200 group-hover:text-white leading-tight line-clamp-2">${deck.name}</span>
          <div class="flex flex-col items-end gap-1 shrink-0">
            <span class="text-[10px] text-muted font-mono">${deck.total_cards} cards</span>
            <button class="sm2-review-btn text-[9px] font-mono px-1 py-0.5 rounded border border-border hover:border-neutral-500 hover:text-white text-muted transition-colors" title="Classic SM-2 Review">
              ${deck.due_count} SM-2
            </button>
          </div>
        </div>
        <div class="flex items-center justify-between">
          <span class="text-[10px] font-mono text-muted">Active Deck</span>
          <div class="flex items-center gap-1.5 shrink-0">
            <span class="add-card-btn p-1 rounded hover:bg-neutral-700 text-neutral-500 hover:text-neutral-200" title="Add flashcard">
              <i data-lucide="plus" class="w-3.5 h-3.5"></i>
            </span>
            <span class="edit-deck-btn p-1 rounded hover:bg-neutral-700 text-neutral-500 hover:text-neutral-200" title="Edit deck">
              <i data-lucide="pencil" class="w-3.5 h-3.5"></i>
            </span>
            <span class="delete-deck-btn p-1 rounded hover:bg-red-500/10 text-neutral-500 hover:text-red-400" title="Delete deck">
              <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
            </span>
          </div>
        </div>
      `;

      card.querySelector(".sm2-review-btn").addEventListener("click", (e) => {
        e.stopPropagation(); // Prevents the main Exam Mode click
        selectDeckForSM2(deck.id, deck.name);
      });
      card.querySelector(".edit-deck-btn").addEventListener("click", (e) => {
        e.stopPropagation();
        openDeckModal(deck);
      });
      card.querySelector(".delete-deck-btn").addEventListener("click", async (e) => {
        e.stopPropagation();
        if (!confirm(`Delete deck "${deck.name}" and all its cards? This can't be undone.`)) return;
        await authFetch(`/decks/${deck.id}`, { method: "DELETE" });
        loadDecks();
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
  // Force Exam Mode as the default
  state.examMode = true; 
  state.currentDeckId = deckId;
  state.examSessionId = null;
  updateBreadcrumbs("study", deckName);

  try {
    const statusRes = await authFetch(`/exam-sessions/${deckId}/status`);
    const statusData = await statusRes.json();
    
    if (statusData.has_active_session) {
      resumeModal.classList.remove("hidden");
      return;
    }
    await startExamSession(deckId);
  } catch (err) {
    console.error("Failed to start exam session:", err);
  }
}

// Dedicated function for the secondary SM-2 button
export async function selectDeckForSM2(deckId, deckName = "Daily Review") {
  state.examMode = false;
  state.currentDeckId = deckId;
  state.examSessionId = null;
  updateBreadcrumbs("review", deckName);
  
  try {
    await enterNormalReview(deckId);
  } catch (err) {
    console.error("Failed to load SM-2 review:", err);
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