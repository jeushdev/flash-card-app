from fastapi import FastAPI
import database as db
from pydantic import BaseModel
import sm2
from fastapi.staticfiles import StaticFiles

class RatingInput(BaseModel):
    rating: str

app = FastAPI()


@app.get("/due-cards")
def due_cards():
    cards = db.get_due_cards()
    due_cards = []
    for card in cards:
        due_cards.append(card.__dict__)
    # convert cards to JSON-friendly format here
    return due_cards

@app.post("/cards/{card_id}/rate")
def rate_card(card_id : int, rating_input : RatingInput):
    rating = rating_input.rating
    card = db.get_card_by_id(card_id)
    updates = sm2.process_rating(card, rating)
    db.update_card_review(card_id, updates)
    return updates


app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")