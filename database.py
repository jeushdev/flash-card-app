from models import Deck, Card
from datetime import date
import sqlite3

def create_card(card):
    with sqlite3.connect("flashcard.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("INSERT INTO cards (front, back, deck_id, rating, repetitions, ease_factor, interval_days, last_reviewed, next_review_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ? )", (card.front, card.back, card.deck_id, card.rating, card.repetitions, card.ease_factor, card.interval_days, card.last_reviewed, card.next_review_date))
        conn.commit()

def get_all_cards():
    with sqlite3.connect("flashcard.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM cards")
        all_rows = cursor.fetchall()
        cards = []
        for row in all_rows:
            cards.append(Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"]))

        return cards

def get_due_cards():
    with sqlite3.connect("flashcard.db") as conn:
        today_str = date.today().isoformat()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM cards WHERE next_review_date <= ?", (today_str,))
        all_rows = cursor.fetchall()
        cards = []
        for row in all_rows:
            cards.append(Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"]))

        return cards

def update_card_rating(card_id, new_rating):
     with sqlite3.connect("flashcard.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("UPDATE cards SET rating = ? WHERE id = ? ", (new_rating, card_id,))
        conn.commit()

def update_card_review(card_id, updates):
    with sqlite3.connect("flashcard.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("UPDATE cards SET rating = ?, ease_factor = ?, repetitions = ?, interval_days = ?, next_review_date = ?, last_reviewed = ? WHERE id = ? ", (updates["rating"], updates["ease_factor"], updates["repetitions"], updates["interval_days"], updates["next_review_date"], updates["last_reviewed"], card_id,))
        conn.commit()

def get_card_by_id(card_id):
    with sqlite3.connect("flashcard.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM cards WHERE id = ?", (card_id,))
        card = cursor.fetchone()
        return Card(card["front"], card["back"], card["deck_id"], card["rating"], card["repetitions"], card["ease_factor"], card["interval_days"], card["last_reviewed"], card["next_review_date"], card["id"])


