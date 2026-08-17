from models import Deck, Card
import database as db

rating_map = {
    "1": "Unfamiliar",
    "2": "Forgotten",
    "3": "Familiar",
    "4": "Mastered"
}

def run_review_session():
    due_cards = db.get_due_cards()

    for card in due_cards:
        print(f"Front : {card.front} ")
        print(f"Back : {card.back} ")
        print()
        print(" 1 : Unfamilliar \n 2 : Forgotten \n 3 : Familiar \n 4 : Mastered")
        while True:
            rating_input = input("Rate (1-4): ")
            if rating_input in rating_map:
                break
            print("Invalid input, try again.")

        rating = rating_map[rating_input]
        db.update_card_rating(card.id, rating)
        print("Card has been rated.")

run_review_session()