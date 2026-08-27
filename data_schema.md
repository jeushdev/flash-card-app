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
    color i forgot what i put here,
    created_on TIMESTAMP NOT NULL DEFAULT now()
);

Decks
- id
- user_id            (FK → Users.id)
- course_id           (FK → Courses.id, NULLABLE — a deck doesn't require a course)
- name
- created_on
- last_opened

CREATE TABLE decks (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id),
    course_id INT REFERENCES courses(id),
    name TEXT NOT NULL,
    created_on TIMESTAMP NOT NULL DEFAULT now(),
    last_opened TIMESTAMP DEFAULT NULL
);

Cards
- id
- deck_id            (FK → Decks.id)
- front
- back
- rating
- repetitions
- ease_factor
- interval_days
- last_reviewed
- next_review_date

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