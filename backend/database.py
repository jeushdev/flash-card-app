from models import Deck, Card, User, Course
from datetime import date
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

def get_all_decks(user_id):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM decks WHERE user_id = %s", (user_id,))
            all_rows = cursor.fetchall()
            decks = []
            for row in all_rows:
                decks.append(Deck(row["name"], row["course_id"], row["created_on"], row["last_opened"], row["id"]))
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
            return User(row["email"], row["username"], row["name"], row["password_hash"], row["id"], row["created_on"])

def create_course(course):
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:

            cursor.execute("INSERT INTO courses (user_id, name, created_on) VALUES (%s, %s, %s) RETURNING id", (course.user_id, course.name, course.created_on))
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
                courses.append(Course(row["user_id"], row["name"], row["id"], row["created_on"]))
            return courses