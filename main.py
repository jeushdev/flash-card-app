from fastapi import FastAPI
import database as db
import json

app = FastAPI()

@app.get("/due-cards")
def due_cards():
    cards = db.get_due_cards()
    due_cards = []
    for card in cards:
        due_cards.append(card.__dict__)
    # convert cards to JSON-friendly format here
    return due_cards