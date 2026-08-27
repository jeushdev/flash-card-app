from models import Deck, Card, User, Course, ExamSession, ExamSessionCard
from datetime import date, datetime, timedelta
import leveling
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

def create_card(card):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:

            cursor.execute("INSERT INTO cards (front, back, deck_id, rating, repetitions, ease_factor, interval_days, last_reviewed, next_review_date) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s )", (card.front, card.back, card.deck_id, card.rating, card.repetitions, card.ease_factor, card.interval_days, card.last_reviewed, card.next_review_date))
        conn.commit()

def get_all_cards():
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM cards")
            all_rows = cursor.fetchall()
            cards = []
            for row in all_rows:
                cards.append(Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"]))

            return cards
        
def get_due_cards(user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            today_str = date.today().isoformat()
            cursor.execute(
                "SELECT cards.* FROM cards "
                "JOIN decks ON cards.deck_id = decks.id "
                "WHERE decks.user_id = %s AND cards.next_review_date <= %s",
                (user_id, today_str))
            all_rows = cursor.fetchall()
            cards = []
            for row in all_rows:
                cards.append(Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"]))
            return cards

def get_due_cards_by_deck(deck_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            today_str = date.today().isoformat()
            cursor.execute(
                "SELECT cards.* FROM cards "
                "JOIN decks ON cards.deck_id = decks.id "
                "WHERE decks.user_id = %s AND cards.deck_id = %s AND cards.next_review_date <= %s",
                (user_id, deck_id, today_str))
            all_rows = cursor.fetchall()
            cards = []
            for row in all_rows:
                cards.append(Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"]))
            return cards

def get_all_cards_by_deck(deck_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT cards.* FROM cards "
                "JOIN decks ON cards.deck_id = decks.id "
                "WHERE decks.user_id = %s AND cards.deck_id = %s",
                (user_id, deck_id))
            all_rows = cursor.fetchall()
            cards = []
            for row in all_rows:
                cards.append(Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"]))
            return cards

def get_card_by_id(card_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT cards.* FROM cards "
                "JOIN decks ON cards.deck_id = decks.id "
                "WHERE cards.id = %s AND decks.user_id = %s",
                (card_id, user_id))
            row = cursor.fetchone()
            if row is None:
                return None
            return Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"])
        
def update_card_rating(card_id, new_rating):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE cards SET rating = %s WHERE id = %s", (new_rating, card_id))
        conn.commit()

def update_card_review(card_id, updates):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE cards SET rating = %s, ease_factor = %s, repetitions = %s, interval_days = %s, next_review_date = %s, last_reviewed = %s WHERE id = %s",
                (updates["rating"], updates["ease_factor"], updates["repetitions"], updates["interval_days"], updates["next_review_date"], updates["last_reviewed"], card_id)
            )
        conn.commit()

def create_deck(deck, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO decks (user_id, name, course_id, created_on, last_opened) VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (user_id, deck.name, deck.course_id, deck.created_on, deck.last_opened)
            )
            new_id = cursor.fetchone()[0]
        conn.commit()
        return new_id

def get_deck_by_id(deck_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM decks WHERE id = %s AND user_id = %s", (deck_id, user_id))
            row = cursor.fetchone()
            if row is None:
                return None
            return Deck(row["name"], row["course_id"], row["created_on"], row["last_opened"], row["id"])

def get_all_decks(user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT decks.*, courses.color AS course_color, "
                "COUNT(cards.id) AS total_cards, "  # <-- CHECK THIS IS HERE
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
                deck_dict["total_cards"] = row["total_cards"]  # <-- AND CHECK THIS IS HERE
                deck_dict["course_color"] = row["course_color"]
                deck_dict["mastery"] = leveling.deck_mastery_fraction(ratings_by_deck[row["id"]])
                decks.append(deck_dict)
            return decks

def clear_tables():
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM cards")
            cursor.execute("DELETE FROM decks")
            cursor.execute("DELETE FROM courses")
            cursor.execute("DELETE FROM users")
        conn.commit()

def create_user(user):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:

            cursor.execute("INSERT INTO users (email, username, name, password_hash, created_on) VALUES (%s, %s, %s, %s, %s) RETURNING id", (user.email, user.username, user.name, user.password_hash, user.created_on))
            new_id = cursor.fetchone()[0]
        conn.commit()
        return new_id

def get_user_by_email(email):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            row = cursor.fetchone()
            if row is None:
                return None
            return User(row["email"], row["username"], row["name"], row["password_hash"], row["id"], row["created_on"], row["xp"], row["level"])

def get_user_by_id(user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return User(row["email"], row["username"], row["name"], row["password_hash"], row["id"], row["created_on"], row["xp"], row["level"])

def add_user_xp(user_id, xp_delta):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE users SET xp = xp + %s WHERE id = %s RETURNING xp", (xp_delta, user_id))
            new_xp = cursor.fetchone()[0]
            new_level = leveling.level_for_xp(new_xp)
            cursor.execute("UPDATE users SET level = %s WHERE id = %s", (new_level, user_id))
        conn.commit()
        return {"xp": new_xp, "level": new_level, "xp_awarded": xp_delta}

def get_deck_ratings(deck_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT rating FROM cards WHERE deck_id = %s", (deck_id,))
            return [row[0] for row in cursor.fetchall()]

def create_course(course):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO courses (user_id, name, color, created_on) VALUES (%s, %s, %s, %s) RETURNING id",
                (course.user_id, course.name, course.color, course.created_on)
            )
            new_id = cursor.fetchone()[0]
        conn.commit()
        return new_id

def get_all_courses(user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM courses WHERE user_id = %s", (user_id,))
            all_rows = cursor.fetchall()
            courses = []
            for row in all_rows:
                courses.append(Course(row["user_id"], row["name"], row["color"], row["id"], row["created_on"]))
            return courses

def get_active_session(deck_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                "SELECT * FROM examsessions WHERE deck_id = %s AND user_id = %s AND status = 'active'",
                (deck_id, user_id)
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return ExamSession(row["user_id"], row["deck_id"], row["status"], row["id"], row["started_on"], row["expires_on"])

def create_session(deck_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO examsessions (user_id, deck_id, status, started_on, expires_on) "
                "VALUES (%s, %s, 'active', %s, %s) RETURNING id",
                (user_id, deck_id, date.today().isoformat(), (datetime.now() + timedelta(hours=24)).isoformat())
            )
            new_id = cursor.fetchone()[0]
        conn.commit()
        return new_id

def set_session_status(session_id, status):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE examsessions SET status = %s WHERE id = %s", (status, session_id))
        conn.commit()

def add_cards_to_session(session_id, card_ids):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            for position, card_id in enumerate(card_ids):
                cursor.execute(
                    "INSERT INTO examsessioncards (session_id, card_id, position) VALUES (%s, %s, %s)",
                    (session_id, card_id, position)
                )
        conn.commit()

def get_session_queue(session_id):
    with psycopg2.connect(DATABASE_URL) as conn:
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

def advance_card(session_id, card_id, mastered):
    with psycopg2.connect(DATABASE_URL) as conn:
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
        conn.commit()
        if remaining == 0:
            set_session_status(session_id, "completed")
        return remaining

def get_session_by_id(session_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM examsessions WHERE id = %s", (session_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return ExamSession(row["user_id"], row["deck_id"], row["status"], row["id"], row["started_on"], row["expires_on"])

def delete_deck(deck_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM decks WHERE id = %s AND user_id = %s", (deck_id, user_id))
            deleted = cursor.rowcount
        conn.commit()
        return deleted > 0

def delete_course(course_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM courses WHERE id = %s AND user_id = %s", (course_id, user_id))
            deleted = cursor.rowcount
        conn.commit()
        return deleted > 0

def delete_card(card_id, user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM cards USING decks "
                "WHERE cards.id = %s AND cards.deck_id = decks.id AND decks.user_id = %s",
                (card_id, user_id)
            )
            deleted = cursor.rowcount
        conn.commit()
        return deleted > 0

def update_deck(deck_id, user_id, name, course_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE decks SET name = %s, course_id = %s WHERE id = %s AND user_id = %s",
                (name, course_id, deck_id, user_id)
            )
            updated = cursor.rowcount
        conn.commit()
        return updated > 0

def update_course(course_id, user_id, name, color):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE courses SET name = %s, color = %s WHERE id = %s AND user_id = %s",
                (name, color, course_id, user_id)
            )
            updated = cursor.rowcount
        conn.commit()
        return updated > 0

def update_card(card_id, user_id, front, back):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE cards SET front = %s, back = %s FROM decks "
                "WHERE cards.id = %s AND cards.deck_id = decks.id AND decks.user_id = %s",
                (front, back, card_id, user_id)
            )
            updated = cursor.rowcount
        conn.commit()
        return updated > 0

