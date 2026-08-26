import { authFetch } from "./api.js";
import { refreshIcons } from "./ui.js";
import { loadDecks } from "./decks.js";

const newCourseBtn = document.getElementById("new-course-btn");
const newDeckBtn = document.getElementById("new-deck-btn");
const courseModal = document.getElementById("course-modal");
const deckModal = document.getElementById("deck-modal");
const cardModal = document.getElementById("card-modal");
const courseForm = document.getElementById("course-form");
const deckForm = document.getElementById("deck-form");
const cardForm = document.getElementById("card-form");
const deckCourseSelect = document.getElementById("deck-course");
const cardModalTitle = document.getElementById("card-modal-title");

let cardModalDeckId = null; // which deck the "Add Card" modal is currently targeting

// ---- Course creation ----
newCourseBtn.addEventListener("click", () => courseModal.classList.remove("hidden"));
document.getElementById("course-cancel-btn").addEventListener("click", () => courseModal.classList.add("hidden"));

courseForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = document.getElementById("course-name").value;
  await authFetch("/courses", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  courseForm.reset();
  courseModal.classList.add("hidden");
});

// ---- Deck creation ----
newDeckBtn.addEventListener("click", async () => {
  await populateCourseDropdown();
  deckModal.classList.remove("hidden");
});
document.getElementById("deck-cancel-btn").addEventListener("click", () => deckModal.classList.add("hidden"));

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

deckForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = document.getElementById("deck-name").value;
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

// ---- Card creation (opened per-deck from decks.js) ----
export function openCardModal(deckId, deckName) {
  cardModalDeckId = deckId;
  cardModalTitle.textContent = `Add Card — ${deckName}`;
  cardModal.classList.remove("hidden");
}
document.getElementById("card-cancel-btn").addEventListener("click", () => cardModal.classList.add("hidden"));

cardForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const front = document.getElementById("card-front").value;
  const back = document.getElementById("card-back").value;
  await authFetch("/cards", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ deck_id: cardModalDeckId, front, back }),
  });
  cardForm.reset();
  // Deliberately left open — likely adding several cards to the same deck in a row
});