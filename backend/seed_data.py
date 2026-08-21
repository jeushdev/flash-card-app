from models import Card, Deck
import database as db
from datetime import date, timedelta

def seed():
    db.create_tables()
    db.clear_tables()

    today = date.today()
    past = (today - timedelta(days=2)).isoformat()
    future = (today + timedelta(days=5)).isoformat()

    geography_id = db.create_deck(Deck("Geography", "GEO101"))
    math_id = db.create_deck(Deck("Math", "MATH101"))
    cs_id = db.create_deck(Deck("Computer Science", "CS101"))

    test_cards = [
        Card("What is the capital of France?", "Paris", deck_id=geography_id, next_review_date=today.isoformat()),
        Card("2 + 2 = ?", "4", deck_id=math_id, next_review_date=past),
        Card("What does CPU stand for?", "Central Processing Unit", deck_id=cs_id, next_review_date=future),
        Card("What is a variable?", "A named container for a value", deck_id=cs_id, next_review_date=today.isoformat()),
    ]

    for card in test_cards:
        db.create_card(card)

    print(f"Seeded 3 decks and {len(test_cards)} cards.")

if __name__ == "__main__":
    seed()