import { escapeHtml } from "./escape.js";
import { authFetch } from "./api.js";
import { refreshIcons, activeContextLabel, updateBreadcrumbs } from "./ui.js";

const deckPicker = document.getElementById("deck-picker");
const cardArea = document.getElementById("card-area");
const doneView = document.getElementById("done-view");
const profileView = document.getElementById("profile-view");
const content = document.getElementById("profile-content");

// --- SPA view swapping (no modal) -----------------------------------

export function showProfileView() {
  deckPicker.classList.add("hidden");
  cardArea.classList.add("hidden");
  doneView.classList.add("hidden");
  profileView.classList.remove("hidden");
  if (activeContextLabel) activeContextLabel.textContent = "Profile";
  loadStats();
}

export function showDashboard() {
  profileView.classList.add("hidden");
  cardArea.classList.add("hidden");
  doneView.classList.add("hidden");
  deckPicker.classList.remove("hidden");
  updateBreadcrumbs("dashboard");
}

export function isProfileOpen() {
  return !profileView.classList.contains("hidden");
}

document.getElementById("profile-back-btn")?.addEventListener("click", showDashboard);

// --- data ----------------------------------------------------------

async function loadStats() {
  content.innerHTML = `<p class="text-xs text-muted font-mono">Loading stats…</p>`;
  try {
    const res = await authFetch("/users/me/stats");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    render(await res.json());
  } catch (err) {
    console.error("Failed to load stats:", err);
    content.innerHTML = `<p class="text-xs text-red-400 font-mono">Couldn't load stats.</p>`;
  }
}

// --- rendering ----------------------------------------------------

function render(s) {
  // XP progress bar fill: between the current level's base XP and the next.
  const base = s.current_level_xp;
  const span = Math.max(s.xp_for_next_level - base, 1);
  const pct = Math.max(0, Math.min(100, ((s.total_xp - base) / span) * 100));
  const toNext = Math.max(s.xp_for_next_level - s.total_xp, 0);

  content.innerHTML = `
    <!-- Header: Level badge + XP progress bar (amber accent) -->
    <div class="bg-card border border-border rounded-xl p-5 space-y-3">
      <div class="flex items-center justify-between">
        <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs font-mono font-medium">
          <i data-lucide="zap" class="w-3.5 h-3.5"></i> Level ${s.current_level}
        </span>
        <span class="text-[10px] font-mono text-muted">
          ${fmt(s.total_xp)} / ${fmt(s.xp_for_next_level)} XP
        </span>
      </div>
      <div class="h-2 w-full bg-surface border border-border rounded-full overflow-hidden">
        <div class="h-full bg-amber-500 rounded-full transition-[width] duration-700" style="width:${pct}%"></div>
      </div>
      <p class="text-[10px] font-mono text-muted">${fmt(toNext)} XP to Level ${s.current_level + 1}</p>
    </div>

    <!-- Global stats: metric cards -->
    <div class="grid grid-cols-2 gap-3">
      ${metricCard("Total XP", fmt(s.total_xp), "sparkles")}
      ${metricCard("Sessions Completed", fmt(s.total_sessions_completed), "check-check")}
    </div>

    <!-- Study activity heatmap -->
    <div class="space-y-2">
      <h2 class="text-sm font-semibold text-neutral-200 tracking-tight">Study Activity</h2>
      ${buildHeatmap(s.heatmap_data)}
    </div>

    <!-- Deck mastery list -->
    <div class="space-y-2">
      <h2 class="text-sm font-semibold text-neutral-200 tracking-tight">Deck Mastery</h2>
      ${buildDeckMastery(s.deck_mastery)}
    </div>
  `;
  refreshIcons();
}

function fmt(n) {
  return Number(n || 0).toLocaleString();
}

function metricCard(label, value, icon) {
  return `
    <div class="bg-card border border-border rounded-xl p-4 flex flex-col gap-2">
      <div class="flex items-center gap-1.5 text-muted">
        <i data-lucide="${icon}" class="w-3.5 h-3.5"></i>
        <span class="text-[10px] font-mono uppercase tracking-wider">${label}</span>
      </div>
      <span class="text-2xl font-semibold text-neutral-100 tracking-tight">${value}</span>
    </div>`;
}

// GitHub-style contribution grid — pure CSS grid, green intensity shades.
// (Amber is reserved for the Level badge / XP bar.)
function buildHeatmap(data) {
  const SHADES = [
    "bg-surface border border-border",
    "bg-emerald-900/60",
    "bg-emerald-700/70",
    "bg-emerald-500/80",
    "bg-emerald-400",
  ];
  const bucket = (n) => (n <= 0 ? 0 : n < 10 ? 1 : n < 20 ? 2 : n < 40 ? 3 : 4);
  const iso = (d) =>
    `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

  const byDate = new Map((data || []).map((d) => [d.date, d.cards_studied]));
  const today = new Date();
  today.setHours(0, 0, 0, 0);

  const start = new Date(today);
  start.setDate(start.getDate() - 363);
  start.setDate(start.getDate() - start.getDay()); // align to Sunday

  const monthLabels = [];
  const weekCols = [];
  let cur = new Date(start);
  let lastMonth = -1;

  while (cur <= today) {
    const cells = [];
    for (let i = 0; i < 7; i++) {
      if (cur > today) {
        cells.push(`<span class="w-3 h-3"></span>`);
      } else {
        const key = iso(cur);
        const count = byDate.get(key) || 0;
        cells.push(
          `<span class="w-3 h-3 rounded-sm ${SHADES[bucket(count)]}" title="${key}: ${count} card${count === 1 ? "" : "s"}"></span>`
        );
      }
      cur.setDate(cur.getDate() + 1);
    }
    const weekStart = new Date(cur);
    weekStart.setDate(weekStart.getDate() - 7);
    monthLabels.push(
      weekStart.getMonth() !== lastMonth
        ? `<span class="text-[9px] font-mono text-muted w-3 shrink-0">${weekStart.toLocaleString("en", { month: "short" })}</span>`
        : `<span class="w-3 shrink-0"></span>`
    );
    lastMonth = weekStart.getMonth();
    weekCols.push(`<div class="grid grid-rows-7 gap-1">${cells.join("")}</div>`);
  }

  return `
    <div class="bg-card border border-border rounded-xl p-4 overflow-x-auto">
      <div class="inline-flex flex-col gap-1 min-w-max">
        <div class="flex gap-1">${monthLabels.join("")}</div>
        <div class="flex gap-1">${weekCols.join("")}</div>
        <div class="flex items-center gap-1 pt-2 text-[9px] font-mono text-muted">
          Less
          ${SHADES.map((c) => `<span class="w-3 h-3 rounded-sm ${c}"></span>`).join("")}
          More
        </div>
      </div>
    </div>`;
}

function buildDeckMastery(decks) {
  if (!decks || !decks.length) {
    return `<p class="text-xs text-muted">No decks yet.</p>`;
  }
  const rows = decks
    .map(
      (d) => `
      <div class="flex items-center justify-between px-4 py-2.5">
        <span class="text-xs text-neutral-200 truncate">${escapeHtml(d.deck_name)}</span>
        <span class="text-[10px] font-mono shrink-0 ${d.times_completed ? "text-amber-400" : "text-muted"}">
          ${d.times_completed}&times; completed
        </span>
      </div>`
    )
    .join("");
  return `<div class="divide-y divide-border border border-border rounded-xl overflow-hidden">${rows}</div>`;
}
