"""Mastery-weighted XP and leveling math.

Pure functions only — no database or HTTP imports. Exam mode is the sole study
flow, so all XP is earned by rating cards during an exam session.
"""

import math

# Ordinal ranking of the rating labels the frontend sends. A never-reviewed card
# sits at "Unfamiliar"; anything unrecognised (None, legacy typos) maps to 0.
RATING_RUNGS = {
    "Unfamiliar": 0,
    "Forgotten": 1,
    "Okay": 2,
    "Familiar": 3,
    "Mastered": 4,
}
MAX_RUNG = 4

BASE_XP = 2                    # awarded on every rating, always
IMPROVEMENT_XP_PER_RUNG = 5    # bonus per rung climbed vs the stored rating
SESSION_COMPLETION_BASE = 15   # flat bonus for clearing a deck's session
SESSION_MASTERY_BONUS = 35     # extra, scaled by deck mastery fraction [0..1]


def rung(rating):
    return RATING_RUNGS.get(rating, 0)


def xp_for_rating(old_rating, new_rating):
    """XP for a single rating event, weighted by how much the rating improved."""
    gain = max(rung(new_rating) - rung(old_rating), 0)
    return BASE_XP + IMPROVEMENT_XP_PER_RUNG * gain


def deck_mastery_fraction(ratings):
    """Average rung across a deck's cards, normalised to [0, 1]."""
    if not ratings:
        return 0.0
    return sum(rung(r) for r in ratings) / (MAX_RUNG * len(ratings))


def xp_for_session_completion(mastery_fraction):
    """Bonus for clearing every card in a deck's exam session."""
    return SESSION_COMPLETION_BASE + round(SESSION_MASTERY_BONUS * mastery_fraction)


def xp_to_reach_level(n):
    """Cumulative XP required to be level ``n`` (L1=0, L2=50, L5=500, L10=2250)."""
    return 25 * n * (n - 1)


def level_for_xp(xp):
    """Largest level whose XP threshold is at or below ``xp`` (floored at 1)."""
    xp = max(int(xp), 0)
    n = int((1 + math.sqrt(1 + 0.16 * xp)) // 2)  # closed-form seed
    while xp_to_reach_level(n + 1) <= xp:          # correct any float error up
        n += 1
    while n > 1 and xp_to_reach_level(n) > xp:     # ... and down
        n -= 1
    return n


def level_progress(xp):
    """Current level plus where ``xp`` sits within it, for a progress bar."""
    xp = max(int(xp), 0)
    level = level_for_xp(xp)
    current_level_xp = xp_to_reach_level(level)
    next_level_xp = xp_to_reach_level(level + 1)
    return {
        "xp": xp,
        "level": level,
        "xp_into_level": xp - current_level_xp,
        "xp_for_next_level": next_level_xp - current_level_xp,
        "next_level_xp": next_level_xp,
    }
