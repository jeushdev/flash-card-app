from models import Deck, Card
import sqlite3

def create_card(card):
    with sqlite3.connect("flash-card-app.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("INSERT INTO cards (front, back) VALUES (?, ?)", (card.front, card.back))
        conn.commit()

def get_all_card():
    with sqlite3.connect("flash-card-app.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM cards")
        all_rows = cursor.fetchall()
        cards = []
        for row in all_rows:
            cards.append(Card(row["front"], row["back"], row["deck_id"], row["rating"], row["repetitions"], row["ease_factor"], row["interval_days"], row["last_reviewed"], row["next_review_date"], row["id"]))

        return cards