from models import Deck, Card, User, Course, ExamSession, ExamSessionCard
from datetime import date, datetime, timedelta
import leveling
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from dotenv import load_dotenv
import os
import threading

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Process-wide connection pool, built lazily so that merely importing this
# module never opens a socket (seed_data.py, review.py and pytest collection
# all import it). The pool's lifetime is owned by the FastAPI lifespan in
# main.py, which calls init_pool() / close_pool().
_pool = None
_pool_lock = threading.Lock()


def _get_pool():
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                _pool = pool.ThreadedConnectionPool(
                    minconn=int(os.getenv("DB_POOL_MIN", "1")),
                    maxconn=int(os.getenv("DB_POOL_MAX", "20")),
                    dsn=DATABASE_URL,
                    # keepalives stop NAT / PgBouncer from silently dropping
                    # idle pooled sockets between requests.
                    keepalives=1,
                    keepalives_idle=30,
                    keepalives_interval=10,
                    keepalives_count=3,
                )
    return _pool


def init_pool():
    """Eagerly build the pool (called from FastAPI lifespan startup)."""
    _get_pool()


def close_pool():
    """Close every pooled connection (called from FastAPI lifespan shutdown)."""
    global _pool
    if _pool is not None:
        with _pool_lock:
            if _pool is not None:
                _pool.closeall()
                _pool = None


@contextmanager
def get_db_connection():
    """Borrow a pooled connection for the duration of one transaction.

    Commits on a clean exit, rolls back on any exception, and always returns
    the connection to the pool. A connection that fails to roll back is
    discarded so the pool opens a fresh one next time instead of handing out
    a dead socket. Pooled connections are NOT autocommit: a write that does
    not reach the commit below is rolled back.
    """
    pool_ = _get_pool()
    conn = pool_.getconn()
    try:
        yield conn
        conn.commit()
    except BaseException:
        try:
            conn.rollback()
        except Exception:
            pool_.putconn(conn, close=True)
            conn = None
        raise
    finally:
        if conn is not None:
            pool_.putconn(conn)


def _row_to_card(row):
    return Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"])


def create_card(card):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO cards (front, back, deck_id, rating, repetitions, ease_factor, interval_days, last_reviewed, next_review_date) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s )", (card.front, card.back, card.deck_id, card.rating, card.repetitions, card.ease_factor, card.interval_days, card.last_reviewed, card.next_review_date))

def get_all_cards():
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM cards")
            return [_row_to_card(row) for row in cursor.fetchall()]

def get_due_cards(user_id):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            today_str = date.today().isoformat()
            cursor.execute(
                "SELECT cards.* FROM cards "
                "JOIN decks ON cards.deck_id = decks.id "
                "WHERE decks.user_id = %s AND cards.next_review_date <= %s",
                (user_id, today_str))
            return [_row_to_card(row) for row in cursor.fetchall()]

def get_due_cards_by_deck(deck_id, user_id):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            today_str = date.today().isoformat()
            cursor.execute(
                "SELECT cards.* FROM cards "
                "JOIN decks ON cards.deck_id = decks.id "
                "WHERE decks.user_id = %s AND cards.deck_id = %s AND cards.next_review_date <= %s",
                (user_id, deck_id, today_str))
            return [_row_to_card(row) for row in cursor.fetchall()]

def _get_all_cards_by_deck(conn, deck_id, user_id):
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            "SELECT cards.* FROM cards "
            "JOIN decks ON cards.deck_id = decks.id "
            "WHERE decks.user_id = %s AND cards.deck_id = %s",
            (user_id, deck_id))
        return [_row_to_card(row) for row in cursor.fetchall()]

def get_all_cards_by_deck(deck_id, user_id):
    with get_db_connection() as conn:
        return _get_all_cards_by_deck(conn, deck_id, user_id)

def _get_card(conn, card_id, user_id):
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            "SELECT cards.* FROM cards "
            "JOIN decks ON cards.deck_id = decks.id "
            "WHERE cards.id = %s AND decks.user_id = %s",
            (card_id, user_id))
        row = cursor.fetchone()
        return None if row is None else _row_to_card(row)

def get_card_by_id(card_id, user_id):
    with get_db_connection() as conn:
        return _get_card(conn, card_id, user_id)

def _update_card_rating(conn, card_id, new_rating):
    with conn.cursor() as cursor:
        cursor.execute("UPDATE cards SET rating = %s WHERE id = %s", (new_rating, card_id))

def update_card_rating(card_id, new_rating):
    with get_db_connection() as conn:
        _update_card_rating(conn, card_id, new_rating)

def update_card_review(card_id, updates):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE cards SET rating = %s, ease_factor = %s, repetitions = %s, interval_days = %s, next_review_date = %s, last_reviewed = %s WHERE id = %s",
                (updates["rating"], updates["ease_factor"], updates["repetitions"], updates["interval_days"], updates["next_review_date"], updates["last_reviewed"], card_id)
            )

def create_deck(deck, user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO decks (user_id, name, course_id, created_on, last_opened) VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (user_id, deck.name, deck.course_id, deck.created_on, deck.last_opened)
            )
            return cursor.fetchone()[0]

def get_deck_by_id(deck_id, user_id):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM decks WHERE id = %s AND user_id = %s", (deck_id, user_id))
            row = cursor.fetchone()
            if row is None:
                return None
            return Deck(row["name"], row["course_id"], row["created_on"], row["last_opened"], row["id"])

def get_all_decks(user_id):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT decks.*, courses.color AS course_color, "
                "COUNT(cards.id) AS total_cards, "
                "COUNT(cards.id) FILTER (WHERE cards.next_review_date <= CURRENT_DATE) AS due_count "
                "FROM decks "
                "LEFT JOIN cards ON cards.deck_id = decks.id "
                "LEFT JOIN courses ON decks.course_id = courses.id "
                "WHERE decks.user_id = %s "
                "GROUP BY decks.id, courses.color "
                "ORDER BY decks.name",
                (user_id,)
            )
            all_rows = cursor.fetchall()

            deck_ids = [row["id"] for row in all_rows]
            ratings_by_deck = {deck_id: [] for deck_id in deck_ids}
            if deck_ids:
                cursor.execute(
                    "SELECT deck_id, rating FROM cards WHERE deck_id = ANY(%s)",
                    (deck_ids,)
                )
                for r in cursor.fetchall():
                    ratings_by_deck[r["deck_id"]].append(r["rating"])

            decks = []
            for row in all_rows:
                deck = Deck(row["name"], row["course_id"], row["created_on"], row["last_opened"], row["id"])
                deck_dict = deck.__dict__
                deck_dict["due_count"] = row["due_count"]
                deck_dict["total_cards"] = row["total_cards"]
                deck_dict["course_color"] = row["course_color"]
                deck_dict["mastery"] = leveling.deck_mastery_fraction(ratings_by_deck[row["id"]])
                decks.append(deck_dict)
            return decks

def clear_tables():
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM cards")
            cursor.execute("DELETE FROM decks")
            cursor.execute("DELETE FROM courses")
            cursor.execute("DELETE FROM users")

def create_user(user):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO users (email, username, name, password_hash, created_on) VALUES (%s, %s, %s, %s, %s) RETURNING id", (user.email, user.username, user.name, user.password_hash, user.created_on))
            return cursor.fetchone()[0]

def get_user_by_email(email):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            row = cursor.fetchone()
            if row is None:
                return None
            return User(row["email"], row["username"], row["name"], row["password_hash"], row["id"], row["created_on"], row["xp"], row["level"])

def get_user_by_id(user_id):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return User(row["email"], row["username"], row["name"], row["password_hash"], row["id"], row["created_on"], row["xp"], row["level"])

def _add_user_xp(conn, user_id, xp_delta):
    with conn.cursor() as cursor:
        cursor.execute("UPDATE users SET xp = xp + %s WHERE id = %s RETURNING xp", (xp_delta, user_id))
        new_xp = cursor.fetchone()[0]
        new_level = leveling.level_for_xp(new_xp)
        cursor.execute("UPDATE users SET level = %s WHERE id = %s", (new_level, user_id))
        return {"xp": new_xp, "level": new_level, "xp_awarded": xp_delta}

def add_user_xp(user_id, xp_delta):
    with get_db_connection() as conn:
        return _add_user_xp(conn, user_id, xp_delta)

def _deck_ratings(conn, deck_id):
    with conn.cursor() as cursor:
        cursor.execute("SELECT rating FROM cards WHERE deck_id = %s", (deck_id,))
        return [row[0] for row in cursor.fetchall()]

def get_deck_ratings(deck_id):
    with get_db_connection() as conn:
        return _deck_ratings(conn, deck_id)

def create_course(course):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO courses (user_id, name, color, created_on) VALUES (%s, %s, %s, %s) RETURNING id",
                (course.user_id, course.name, course.color, course.created_on)
            )
            return cursor.fetchone()[0]

def get_all_courses(user_id):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM courses WHERE user_id = %s", (user_id,))
            courses = []
            for row in cursor.fetchall():
                courses.append(Course(row["user_id"], row["name"], row["color"], row["id"], row["created_on"]))
            return courses

def _get_active_session(conn, deck_id, user_id):
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            "SELECT * FROM examsessions WHERE deck_id = %s AND user_id = %s AND status = 'active'",
            (deck_id, user_id)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return ExamSession(row["user_id"], row["deck_id"], row["status"], row["id"], row["started_on"], row["expires_on"])

def get_active_session(deck_id, user_id):
    with get_db_connection() as conn:
        return _get_active_session(conn, deck_id, user_id)

def _create_session(conn, deck_id, user_id):
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO examsessions (user_id, deck_id, status, started_on, expires_on) "
            "VALUES (%s, %s, 'active', %s, %s) RETURNING id",
            (user_id, deck_id, date.today().isoformat(), (datetime.now() + timedelta(hours=24)).isoformat())
        )
        return cursor.fetchone()[0]

def create_session(deck_id, user_id):
    with get_db_connection() as conn:
        return _create_session(conn, deck_id, user_id)

def _set_session_status(conn, session_id, status):
    with conn.cursor() as cursor:
        cursor.execute("UPDATE examsessions SET status = %s WHERE id = %s", (status, session_id))

def set_session_status(session_id, status):
    with get_db_connection() as conn:
        _set_session_status(conn, session_id, status)

def _add_cards_to_session(conn, session_id, card_ids):
    with conn.cursor() as cursor:
        for position, card_id in enumerate(card_ids):
            cursor.execute(
                "INSERT INTO examsessioncards (session_id, card_id, position) VALUES (%s, %s, %s)",
                (session_id, card_id, position)
            )

def add_cards_to_session(session_id, card_ids):
    with get_db_connection() as conn:
        _add_cards_to_session(conn, session_id, card_ids)

def get_session_queue(session_id):
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT examsessioncards.id AS esc_id, examsessioncards.position, cards.* "
                "FROM examsessioncards "
                "JOIN cards ON examsessioncards.card_id = cards.id "
                "WHERE examsessioncards.session_id = %s "
                "ORDER BY examsessioncards.position ASC",
                (session_id,)
            )
            return cursor.fetchall()

def _advance_card(conn, session_id, card_id, mastered):
    with conn.cursor() as cursor:
        if mastered:
            cursor.execute(
                "DELETE FROM examsessioncards WHERE session_id = %s AND card_id = %s",
                (session_id, card_id)
            )
        else:
            cursor.execute(
                "SELECT COALESCE(MAX(position), 0) + 1 FROM examsessioncards WHERE session_id = %s",
                (session_id,)
            )
            new_position = cursor.fetchone()[0]
            cursor.execute(
                "UPDATE examsessioncards SET position = %s WHERE session_id = %s AND card_id = %s",
                (new_position, session_id, card_id)
            )
        cursor.execute(
            "SELECT COUNT(*) FROM examsessioncards WHERE session_id = %s", (session_id,)
        )
        remaining = cursor.fetchone()[0]

        # Mark the session complete in the same transaction that emptied it.
        if remaining == 0:
            cursor.execute("UPDATE examsessions SET status = 'completed' WHERE id = %s", (session_id,))
        return remaining

def advance_card(session_id, card_id, mastered):
    with get_db_connection() as conn:
        return _advance_card(conn, session_id, card_id, mastered)

def _bump_activity(conn, user_id, cards_delta=0, sessions_delta=0):
    """Upsert today's activity_logs row, incrementing the given counters."""
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO activity_logs (user_id, study_date, cards_studied, sessions_completed) "
            "VALUES (%s, CURRENT_DATE, %s, %s) "
            "ON CONFLICT (user_id, study_date) DO UPDATE SET "
            "  cards_studied      = activity_logs.cards_studied      + EXCLUDED.cards_studied, "
            "  sessions_completed = activity_logs.sessions_completed + EXCLUDED.sessions_completed",
            (user_id, cards_delta, sessions_delta),
        )


def _increment_deck_completions(conn, deck_id):
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE decks SET times_completed = times_completed + 1 WHERE id = %s",
            (deck_id,),
        )


def _get_session(conn, session_id):
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("SELECT * FROM examsessions WHERE id = %s", (session_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return ExamSession(row["user_id"], row["deck_id"], row["status"], row["id"], row["started_on"], row["expires_on"])

def get_session_by_id(session_id):
    with get_db_connection() as conn:
        return _get_session(conn, session_id)


# --- Composite transactions -------------------------------------------------
# These run a whole route's DB work on ONE pooled connection in ONE
# transaction. Callers in main.py stay thin; HTTPException stays out of here
# (composites return sentinels the route maps to HTTP errors).

def start_exam_session_tx(deck_id, user_id):
    """Abandon any active session, create a fresh one and seed its queue."""
    with get_db_connection() as conn:
        existing = _get_active_session(conn, deck_id, user_id)
        if existing is not None:
            _set_session_status(conn, existing.id, "abandoned")
        new_id = _create_session(conn, deck_id, user_id)
        cards = _get_all_cards_by_deck(conn, deck_id, user_id)
        _add_cards_to_session(conn, new_id, [c.id for c in cards])
    return new_id, cards

def rate_exam_card_tx(session_id, card_id, new_rating, user_id):
    """Re-rate a card, advance the exam queue and award XP atomically.

    Also logs today's activity (cards_studied += 1 per rating) and, on the
    rating that clears the session, bumps sessions_completed and the deck's
    times_completed counter — all in the same transaction.

    Returns {"ok": False, "reason": ...} when the session or card is not
    found / not owned by the user; otherwise the data the route needs.
    """
    with get_db_connection() as conn:
        session = _get_session(conn, session_id)
        if session is None or session.user_id != user_id:
            return {"ok": False, "reason": "session_not_found"}
        card = _get_card(conn, card_id, user_id)
        if card is None:
            return {"ok": False, "reason": "card_not_found"}

        xp_awarded = leveling.xp_for_rating(card.rating, new_rating)
        _update_card_rating(conn, card_id, new_rating)
        _bump_activity(conn, user_id, cards_delta=1)

        remaining = _advance_card(conn, session_id, card_id, new_rating == "Mastered")
        if remaining == 0:
            ratings = _deck_ratings(conn, session.deck_id)
            xp_awarded += leveling.xp_for_session_completion(
                leveling.deck_mastery_fraction(ratings))
            _bump_activity(conn, user_id, sessions_delta=1)
            _increment_deck_completions(conn, session.deck_id)

        progress = _add_user_xp(conn, user_id, xp_awarded)

    return {
        "ok": True,
        "remaining": remaining,
        "xp_awarded": xp_awarded,
        "xp": progress["xp"],
    }


def get_user_stats(user_id):
    """Everything GET /users/me/stats needs, in one pooled connection.

    Returns None when the user does not exist.
    """
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT xp FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            total_xp = row["xp"] or 0

            # Completed exam sessions are the authoritative session count:
            # examsessions.status flips to 'completed' in _advance_card.
            cursor.execute(
                "SELECT COUNT(*) AS n FROM examsessions "
                "WHERE user_id = %s AND status = 'completed'",
                (user_id,),
            )
            total_sessions_completed = cursor.fetchone()["n"]

            cursor.execute(
                "SELECT name AS deck_name, times_completed FROM decks "
                "WHERE user_id = %s ORDER BY times_completed DESC, name ASC",
                (user_id,),
            )
            deck_mastery = [dict(r) for r in cursor.fetchall()]

            # ~53 weeks of history for the contribution grid.
            cursor.execute(
                "SELECT study_date, cards_studied FROM activity_logs "
                "WHERE user_id = %s AND study_date > CURRENT_DATE - 371 "
                "ORDER BY study_date ASC",
                (user_id,),
            )
            heatmap_data = [
                {"date": r["study_date"].isoformat(), "cards_studied": r["cards_studied"]}
                for r in cursor.fetchall()
            ]

    # Same level curve as GET /me and the XP header widget
    # (leveling.level_progress). xp_for_next_level / current_level_xp are
    # absolute cumulative XP thresholds, so the frontend can draw the bar
    # without re-deriving the curve.
    progress = leveling.level_progress(total_xp)
    return {
        "total_xp": total_xp,
        "current_level": progress["level"],
        "current_level_xp": progress["xp"] - progress["xp_into_level"],
        "xp_for_next_level": progress["next_level_xp"],
        "total_sessions_completed": total_sessions_completed,
        "deck_mastery": deck_mastery,
        "heatmap_data": heatmap_data,
    }


def delete_deck(deck_id, user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM decks WHERE id = %s AND user_id = %s", (deck_id, user_id))
            return cursor.rowcount > 0

def delete_course(course_id, user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM courses WHERE id = %s AND user_id = %s", (course_id, user_id))
            return cursor.rowcount > 0

def delete_card(card_id, user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM cards USING decks "
                "WHERE cards.id = %s AND cards.deck_id = decks.id AND decks.user_id = %s",
                (card_id, user_id)
            )
            return cursor.rowcount > 0

def update_deck(deck_id, user_id, name, course_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE decks SET name = %s, course_id = %s WHERE id = %s AND user_id = %s",
                (name, course_id, deck_id, user_id)
            )
            return cursor.rowcount > 0

def update_course(course_id, user_id, name, color):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE courses SET name = %s, color = %s WHERE id = %s AND user_id = %s",
                (name, color, course_id, user_id)
            )
            return cursor.rowcount > 0

def update_card(card_id, user_id, front, back):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE cards SET front = %s, back = %s FROM decks "
                "WHERE cards.id = %s AND cards.deck_id = decks.id AND decks.user_id = %s",
                (front, back, card_id, user_id)
            )
            return cursor.rowcount > 0
