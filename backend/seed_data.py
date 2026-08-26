from models import Card, Deck, Course, User
import database as db
import security as sec
from datetime import date, timedelta

def seed():
    db.clear_tables()

    today = date.today()
    past = (today - timedelta(days=2)).isoformat()
    future = (today + timedelta(days=5)).isoformat()

    # Two test users
    alice = User("alice@example.com", "alice", "Alice Test", sec.hash_password("password123"))
    alice_id = db.create_user(alice)

    bob = User("bob@example.com", "bob", "Bob Test", sec.hash_password("password123"))
    bob_id = db.create_user(bob)

    # Alice's data: a course, two decks (one linked, one not), cards in each
    alice_course = Course(alice_id, "Computer Science")
    alice_course_id = db.create_course(alice_course)

    alice_cs_deck = Deck("Data Structures", alice_course_id)
    alice_cs_deck_id = db.create_deck(alice_cs_deck, alice_id)

    alice_hobby_deck = Deck("Trivia")  # no course
    alice_hobby_deck_id = db.create_deck(alice_hobby_deck, alice_id)

    alice_cards = [
        Card("What is a stack?", "LIFO data structure", deck_id=alice_cs_deck_id, next_review_date=today.isoformat()),
        Card("What is a queue?", "FIFO data structure", deck_id=alice_cs_deck_id, next_review_date=past),
        Card("Capital of Japan?", "Tokyo", deck_id=alice_hobby_deck_id, next_review_date=today.isoformat()),
        Card("Capital of Peru?", "Lima", deck_id=alice_hobby_deck_id, next_review_date=future),
    ]
    for card in alice_cards:
        db.create_card(card)

    # Bob's data: a different course, one deck, cards
    bob_course = Course(bob_id, "Biology")
    bob_course_id = db.create_course(bob_course)

    bob_deck = Deck("Cell Biology", bob_course_id)
    bob_deck_id = db.create_deck(bob_deck, bob_id)

    bob_cards = [
        Card("What is mitochondria?", "The powerhouse of the cell", deck_id=bob_deck_id, next_review_date=today.isoformat()),
        Card("What is a ribosome?", "Protein synthesis site", deck_id=bob_deck_id, next_review_date=past),
    ]
    for card in bob_cards:
        db.create_card(card)

    print(f"Seeded 2 users, 2 courses, 3 decks, {len(alice_cards) + len(bob_cards)} cards.")
    print(f"Alice login: alice@example.com / password123")
    print(f"Bob login: bob@example.com / password123")

if __name__ == "__main__":
    seed()