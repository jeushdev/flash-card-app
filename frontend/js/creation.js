import { authFetch } from "./api.js";
import { loadDecks } from "./decks.js";

const newCourseBtn = document.getElementById("new-course-btn");
const newDeckBtn = document.getElementById("new-deck-btn");
const btnOpenBulkImport = document.getElementById("btn-open-bulk-import");
const bulkCancelBtn = document.getElementById("bulk-cancel-btn");

const courseModal = document.getElementById("course-modal");
const deckModal = document.getElementById("deck-modal");
const cardModal = document.getElementById("card-modal");
const bulkModal = document.getElementById("bulk-modal");

const courseForm = document.getElementById("course-form");
const deckForm = document.getElementById("deck-form");
const cardForm = document.getElementById("card-form");
const bulkForm = document.getElementById("bulk-form");

const deckCourseSelect = document.getElementById("deck-course");
const cardModalTitle = document.getElementById("card-modal-title");

let cardModalDeckId = null;

export function initializeCreationListeners() {
  // Course creation modal
  newCourseBtn.addEventListener("click", () => courseModal.classList.remove("hidden"));
  document.getElementById("course-cancel-btn").addEventListener("click", () => courseModal.classList.add("hidden"));

  courseForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("course-name").value.trim();
    await authFetch("/courses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name }),
    });
    courseForm.reset();
    courseModal.classList.add("hidden");
    loadDecks();
  });

  // Deck creation modal
  newDeckBtn.addEventListener("click", async () => {
    await populateCourseDropdown();
    deckModal.classList.remove("hidden");
  });
  document.getElementById("deck-cancel-btn").addEventListener("click", () => deckModal.classList.add("hidden"));

  deckForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("deck-name").value.trim();
    const courseIdRaw = deckCourseSelect.value;
    const course_id = courseIdRaw ? parseInt(courseIdRaw) : null;
    await authFetch("/decks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, course_id }),
    });
    deckForm.reset();
    deckModal.classList.add("hidden");
    loadDecks();
  });

  // Card creation modal
  document.getElementById("card-cancel-btn").addEventListener("click", () => cardModal.classList.add("hidden"));

  cardForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const front = document.getElementById("card-front-input").value.trim();
    const back = document.getElementById("card-back-input").value.trim();
    await authFetch("/cards", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ deck_id: cardModalDeckId, front, back }),
    });
    cardForm.reset();
  });

  // Bulk import modal
  btnOpenBulkImport.addEventListener("click", () => bulkModal.classList.remove("hidden"));
  bulkCancelBtn.addEventListener("click", () => bulkModal.classList.add("hidden"));

  bulkForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const deckId = parseInt(document.getElementById("bulk-deck-select").value);
    let delimiter = document.getElementById("bulk-delimiter-select").value;
    if (delimiter === "\\t") delimiter = "\t";

    const rawPayload = document.getElementById("bulk-text-payload").value;
    const lines = rawPayload.split("\n").filter((line) => line.trim().length > 0);

    const cards = [];
    for (const line of lines) {
      const parts = line.split(delimiter);
      if (parts.length >= 2) {
        cards.push({
          deck_id: deckId,
          front: parts[0].trim(),
          back: parts.slice(1).join(delimiter).trim(),
        });
      }
    }

    if (cards.length === 0) {
      alert("No valid card pairs identified. Ensure each line matches your selected delimiter.");
      return;
    }

    const statusMsg = document.getElementById("bulk-status-msg");
    const submitBtn = document.getElementById("bulk-submit-btn");
    statusMsg.classList.remove("hidden");
    statusMsg.textContent = `Importing 0 / ${cards.length} cards...`;
    submitBtn.disabled = true;

    // Chunked concurrent dispatch (batches of 5)
    const BATCH_SIZE = 5;
    let completed = 0;

    for (let i = 0; i < cards.length; i += BATCH_SIZE) {
      const batch = cards.slice(i, i + BATCH_SIZE);
      await Promise.all(
        batch.map((card) =>
          authFetch("/cards", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(card),
          })
        )
      );
      completed += batch.length;
      statusMsg.textContent = `Importing ${completed} / ${cards.length} cards...`;
    }

    submitBtn.disabled = false;
    statusMsg.classList.add("hidden");
    bulkForm.reset();
    bulkModal.classList.add("hidden");
    alert(`Successfully imported ${cards.length} cards.`);
  });
}

async function populateCourseDropdown() {
  const res = await authFetch("/courses");
  const courses = await res.json();
  deckCourseSelect.innerHTML = `<option value="">No course</option>`;
  courses.forEach((course) => {
    const option = document.createElement("option");
    option.value = course.id;
    option.textContent = course.name;
    deckCourseSelect.appendChild(option);
  });
}

export function openCardModal(deckId, deckName) {
  cardModalDeckId = deckId;
  cardModalTitle.textContent = `Add Card — ${deckName}`;
  cardModal.classList.remove("hidden");
}