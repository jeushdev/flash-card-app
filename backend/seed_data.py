from models import Card, Deck
import database as db
from datetime import date, timedelta

def seed():
    db.clear_tables()

    today = date.today()
    past = (today - timedelta(days=2)).isoformat()
    future = (today + timedelta(days=5)).isoformat()

    deck_names = [
        ("Geography", "GEO101"),
        ("Computer Science", "CS101"),
    ]

    TEST_USER_ID = 1

    for deck_name, course in deck_names:
        deck_id = db.create_deck(Deck(deck_name, course), TEST_USER_ID)

        for i in range(1, 21):
            # Mix due dates: mostly due today, some overdue, some future
            if i % 5 == 0:
                next_review = future
            elif i % 7 == 0:
                next_review = past
            else:
                next_review = today.isoformat()

            card = Card(
                front=f"{deck_name} question {i}",
                back=f"{deck_name} answer {i}",
                deck_id=deck_id,
                next_review_date=next_review
            )
            db.create_card(card)

    print(f"Seeded {len(deck_names)} decks with 20 cards each (40 total).")

if __name__ == "__main__":
    seed()