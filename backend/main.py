from fastapi import FastAPI, HTTPException
import database as db
import models
from pydantic import BaseModel
import sm2
from fastapi.staticfiles import StaticFiles
import security as sec

class RatingInput(BaseModel):
    rating: str

class DeckInput(BaseModel):
    name: str
    course: str

class AccountInput(BaseModel):
    email: str
    username: str
    name: str
    password: str

class LoginInput(BaseModel):
    email: str
    password: str


app = FastAPI()


@app.get("/due-cards")
def get_due_cards():
    cards = db.get_due_cards()
    due_cards = []
    for card in cards:
        due_cards.append(card.__dict__)
    # convert cards to JSON-friendly format here
    return due_cards

@app.get("/due-cards/{deck_id}")
def get_due_cards_by_deck(deck_id: int):
    cards = db.get_due_cards_by_deck(deck_id)
    due_cards = []
    for card in cards:
        due_cards.append(card.__dict__)
    return due_cards

@app.get("/exam-cards/{deck_id}")
def get_all_cards_by_deck(deck_id : int):
    cards = db.get_all_cards_by_deck(deck_id)
    all_cards = []
    for card in cards:
        all_cards.append(card.__dict__)
    return all_cards

@app.post("/cards/{card_id}/rate")
def rate_card(card_id : int, rating_input : RatingInput):
    rating = rating_input.rating
    card = db.get_card_by_id(card_id)
    updates = sm2.process_rating(card, rating)
    db.update_card_review(card_id, updates)
    return updates

@app.get("/decks")
def get_decks():
    decks = db.get_all_decks()
    all_decks = []
    for deck in decks:
        all_decks.append(deck.__dict__)
    return all_decks

@app.post("/decks")
def create_deck(deck_input: DeckInput):
    new_deck = models.Deck(deck_input.name)
    db.create_deck(new_deck)
    return new_deck.__dict__

@app.post("/signup")
def signup(account_input: AccountInput):
    hashed_password = sec.hash_password(account_input.password)
    new_account = models.User(account_input.email, account_input.username, account_input.name, hashed_password)
    new_id = db.create_user(new_account)
    return {"id": new_id, "email": new_account.email, "username": new_account.username, "name": new_account.name}

@app.post("/login")
def login(login_input: LoginInput):
    account = db.get_user_by_email(login_input.email)
    if account is None or not sec.verify_password(login_input.password, account.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = sec.create_access_token(account.id)
    return {"access_token": token, "token_type": "bearer"}


app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")