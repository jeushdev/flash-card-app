import { authFetch } from "./api.js";
import { state } from "./state.js";
import {
  xpWidget,
  xpLevelLabel,
  xpBarFill,
  xpFlash,
  levelupToast,
} from "./ui.js";

// Pull the level-progress fields out of any payload that carries them
// (GET /me or the POST /exam-sessions/{id}/rate response).
export function applyProgress(data) {
  if (typeof data.xp === "number") state.xp = data.xp;
  if (typeof data.level === "number") state.level = data.level;
  if (typeof data.xp_into_level === "number") state.xp_into_level = data.xp_into_level;
  if (typeof data.xp_for_next_level === "number") state.xp_for_next_level = data.xp_for_next_level;
}

export async function loadProfile() {
  try {
    const res = await authFetch("/me");
    applyProgress(await res.json());
  } catch (err) {
    console.error("Failed to load profile:", err);
  }
  updateXpWidget();
}

export function updateXpWidget() {
  if (!xpWidget) return;
  const span = state.xp_for_next_level || 1;
  const pct = Math.max(0, Math.min(100, (state.xp_into_level / span) * 100));
  if (xpLevelLabel) xpLevelLabel.textContent = `Lv ${state.level}`;
  if (xpBarFill) xpBarFill.style.width = `${pct}%`;
  xpWidget.title = `${state.xp_into_level} / ${state.xp_for_next_level} XP`;
}

export function flashXpGain(amount) {
  if (!xpFlash || !amount) return;
  xpFlash.textContent = `+${amount} XP`;
  xpFlash.classList.remove("animate-xp-pop");
  void xpFlash.offsetWidth; // force reflow so the animation restarts
  xpFlash.classList.add("animate-xp-pop");
}

export function celebrateLevelUp(level) {
  if (xpLevelLabel) {
    xpLevelLabel.classList.add("scale-125");
    setTimeout(() => xpLevelLabel.classList.remove("scale-125"), 600);
  }
  if (!levelupToast) return;
  levelupToast.textContent = `Level ${level} reached`;
  levelupToast.classList.remove("hidden");
  requestAnimationFrame(() => levelupToast.classList.remove("opacity-0"));
  setTimeout(() => {
    levelupToast.classList.add("opacity-0");
    setTimeout(() => levelupToast.classList.add("hidden"), 300);
  }, 2500);
}

// Mastery pill for a deck card. `fraction` is 0..1 (deck.mastery from GET /decks).
export function masteryBadge(fraction) {
  const pct = Math.round((fraction || 0) * 100);
  let tier;
  if (pct < 34) tier = "text-red-400 border-red-500/30 bg-red-500/10";
  else if (pct < 67) tier = "text-amber-400 border-amber-500/30 bg-amber-500/10";
  else tier = "text-emerald-400 border-emerald-500/30 bg-emerald-500/10";
  return `<span class="text-[10px] font-mono px-1.5 py-0.5 rounded border ${tier}" title="Deck mastery">${pct}%</span>`;
}
