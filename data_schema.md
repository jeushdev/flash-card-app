Users
- id
- email             (unique)
- username           (unique)
- name
- password_hash
- created_on
- xp                 (lifetime accumulated XP, mastery-weighted)
- level              (current level, derived from xp but stored denormalized)

CREATE TABLE users (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    created_on TIMESTAMP NOT NULL DEFAULT now(),
    xp INT NOT NULL DEFAULT 0,
    level INT NOT NULL DEFAULT 1
);

Courses
- id
- user_id            (FK → Users.id)
- color
- name
- created_on

CREATE TABLE courses (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id),
    name TEXT NOT NULL,
    color TEXT NOT NULL DEFAULT 'gray',
    created_on TIMESTAMP NOT NULL DEFAULT now()
);

Decks
- id
- user_id            (FK → Users.id)
- course_id           (FK → Courses.id, NULLABLE — a deck doesn't require a course)
- name
- created_on
- last_opened
- times_completed    (Deck Mastery: count of exam sessions for this deck cleared to completion;
                      incremented by database.rate_exam_card_tx when remaining hits 0)

CREATE TABLE decks (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id),
    course_id INT REFERENCES courses(id),
    name TEXT NOT NULL,
    created_on TIMESTAMP NOT NULL DEFAULT now(),
    last_opened TIMESTAMP DEFAULT NULL,
    times_completed INT NOT NULL DEFAULT 0
);

Cards
- id
- deck_id            (FK → Decks.id)
- front
- back
- rating             (exam-mode mastery signal: 'Unfamiliar' → 'Forgotten' → 'Okay' → 'Familiar' → 'Mastered';
                      written by POST /exam-sessions/{id}/rate, read by leveling.xp_for_rating and
                      leveling.deck_mastery_fraction)
- repetitions        (legacy SM-2 — retained, no longer written)
- ease_factor        (legacy SM-2 — retained, no longer written)
- interval_days      (legacy SM-2 — retained, no longer written)
- last_reviewed      (legacy SM-2 — retained, no longer written)
- next_review_date   (legacy SM-2 — retained, no longer written)

CREATE TABLE cards (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    deck_id INT NOT NULL REFERENCES decks(id),
    front TEXT NOT NULL,
    back TEXT NOT NULL,
    rating TEXT NOT NULL DEFAULT 'Unfamiliar',
    repetitions INT NOT NULL DEFAULT 0,
    ease_factor FLOAT NOT NULL DEFAULT 2.5,
    interval_days INT NOT NULL DEFAULT 0,
    last_reviewed DATE DEFAULT NULL,
    next_review_date DATE NOT NULL DEFAULT CURRENT_DATE
);

ExamSessions
- id
- user_id            (FK → Users.id)
- deck_id             (FK → Decks.id)
- status              ("active" / "completed")
- started_on
- expires_on

CREATE TABLE examsessions (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id),
    deck_id INT NOT NULL REFERENCES decks(id),
    status TEXT NOT NULL,
    started_on TIMESTAMP NOT NULL DEFAULT now(),
    expires_on TIMESTAMP NOT NULL
);

ExamSessionCards
- id
- session_id          (FK → ExamSessions.id)
- card_id              (FK → Cards.id)
- position

CREATE TABLE examsessioncards (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session_id INT NOT NULL REFERENCES examsessions(id),
    card_id INT NOT NULL REFERENCES cards(id),
    position INT NOT NULL
);

ActivityLogs
- id
- user_id            (FK → Users.id, ON DELETE CASCADE)
- study_date         (DATE; one row per user per calendar day — UNIQUE (user_id, study_date))
- cards_studied      (ratings submitted that day; +1 per POST /exam-sessions/{id}/rate)
- sessions_completed (exam sessions cleared that day; +1 when a session's queue empties)

CREATE TABLE activity_logs (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    study_date DATE NOT NULL DEFAULT CURRENT_DATE,
    cards_studied INT NOT NULL DEFAULT 0,
    sessions_completed INT NOT NULL DEFAULT 0,
    UNIQUE (user_id, study_date)
);
CREATE INDEX idx_activity_logs_user_date ON activity_logs (user_id, study_date);

Applied by backend/migrations/002_profile_stats.sql.


API payload notes (not columns)

GET /decks — each deck is the Decks row plus computed fields:
  - total_cards     (count of cards in the deck)
  - due_count       (legacy SM-2 count; cards with next_review_date <= today)
  - course_color    (color of the linked course, or null)
  - mastery         (0.0–1.0: average cards.rating rung / 4 across the deck; 0.0 if empty)

GET /me — { username, name, xp, level, xp_into_level, xp_for_next_level, next_level_xp }
  Level curve: cumulative XP to reach level N = 25 * N * (N - 1). See backend/leveling.py.

GET /users/me/stats — Profile & Stats view payload:
  {
    total_xp,
    current_level, current_level_xp, xp_for_next_level
        (current_level_xp / xp_for_next_level are ABSOLUTE cumulative XP thresholds:
         bar fill = (total_xp - current_level_xp) / (xp_for_next_level - current_level_xp)),
    total_sessions_completed (count of examsessions with status='completed'),
    deck_mastery: [{ deck_name, times_completed }, ...]  (all of the user's decks, most-completed first),
    heatmap_data: [{ date: "YYYY-MM-DD", cards_studied }, ...]  (activity_logs, last ~53 weeks)
  }
  Level curve: same as GET /me — cumulative XP to reach level N = 25 * N * (N - 1),
  via leveling.level_progress(). The header widget, GET /me and this endpoint all agree.