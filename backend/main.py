import os
from contextlib import asynccontextmanager
from pathlib import Path

import anyio
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import database as db
import models
import sm2
import leveling
import security as sec

# --- Pydantic Schemas ---

class RatingInput(BaseModel):
    rating: str

class CardInput(BaseModel):
    deck_id: int
    front: str
    back: str

class DeckInput(BaseModel):
    name: str
    course_id: int | None = None

class AccountInput(BaseModel):
    email: str
    username: str
    name: str
    password: str

class LoginInput(BaseModel):
    email: str
    password: str

class CourseInput(BaseModel):
    name: str
    color: str = "gray"

class ExamRateInput(BaseModel):
    card_id: int
    rating: str


# --- App Initialization ---

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm the DB pool once at boot so the first request doesn't pay the
    # handshake. Cap the sync-route threadpool below the pool ceiling so
    # ThreadedConnectionPool.getconn() can never raise "pool exhausted"
    # (it does not block when full). Invariant: DB_THREAD_LIMIT < DB_POOL_MAX.
    db.init_pool()
    anyio.to_thread.current_default_thread_limiter().total_tokens = int(
        os.getenv("DB_THREAD_LIMIT", "15")
    )
    try:
        yield
    finally:
        db.close_pool()


app = FastAPI(title="Spaced Repetition & Flashcard API", lifespan=lifespan)

# Add CORS Middleware
# The frontend is served by this app, so cross-origin access is off by default.
# Set ALLOWED_ORIGINS (comma-separated) if it is ever hosted elsewhere.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)

# --- Auth Helper ---

def get_current_user_id(authorization: str = Header(...)) -> int:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    token = authorization.replace("Bearer ", "")
    user_id = sec.decode_access_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user_id


# --- Health Check ---

@app.get("/health")
def health_check():
    return {"status": "healthy"}


# --- Auth Routes ---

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

@app.get("/me")
def get_me(user_id: int = Depends(get_current_user_id)):
    user = db.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"username": user.username, "name": user.name, **leveling.level_progress(user.xp)}

@app.get("/users/me/stats")
def get_my_stats(user_id: int = Depends(get_current_user_id)):
    stats = db.get_user_stats(user_id)
    if stats is None:
        raise HTTPException(status_code=404, detail="User not found")
    return stats


# --- Decks ---

@app.get("/decks")
def get_decks(user_id: int = Depends(get_current_user_id)):
    return db.get_all_decks(user_id)

@app.post("/decks")
def create_deck(deck_input: DeckInput, user_id: int = Depends(get_current_user_id)):
    new_deck = models.Deck(deck_input.name, deck_input.course_id)
    db.create_deck(new_deck, user_id)
    return new_deck.__dict__

@app.put("/decks/{deck_id}")
def update_deck(deck_id: int, deck_input: DeckInput, user_id: int = Depends(get_current_user_id)):
    success = db.update_deck(deck_id, user_id, deck_input.name, deck_input.course_id)
    if not success:
        raise HTTPException(status_code=404, detail="Deck not found")
    return {"updated": True}

@app.delete("/decks/{deck_id}")
def delete_deck(deck_id: int, user_id: int = Depends(get_current_user_id)):
    success = db.delete_deck(deck_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Deck not found")
    return {"deleted": True}


# --- Courses ---

@app.get("/courses")
def get_courses(user_id: int = Depends(get_current_user_id)):
    courses = db.get_all_courses(user_id)
    return [course.__dict__ for course in courses]

@app.post("/courses")
def create_course(course_input: CourseInput, user_id: int = Depends(get_current_user_id)):
    new_course = models.Course(user_id, course_input.name, course_input.color)
    db.create_course(new_course)
    return new_course.__dict__

@app.put("/courses/{course_id}")
def update_course(course_id: int, course_input: CourseInput, user_id: int = Depends(get_current_user_id)):
    success = db.update_course(course_id, user_id, course_input.name, course_input.color)
    if not success:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"updated": True}

@app.delete("/courses/{course_id}")
def delete_course(course_id: int, user_id: int = Depends(get_current_user_id)):
    success = db.delete_course(course_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"deleted": True}


# --- Cards & Spaced Repetition (SM-2) ---

@app.get("/due-cards")
def get_due_cards(user_id: int = Depends(get_current_user_id)):
    cards = db.get_due_cards(user_id)
    return [card.__dict__ for card in cards]

@app.get("/due-cards/{deck_id}")
def get_due_cards_by_deck(deck_id: int, user_id: int = Depends(get_current_user_id)):
    cards = db.get_due_cards_by_deck(deck_id, user_id)
    return [card.__dict__ for card in cards]

@app.get("/exam-cards/{deck_id}")
def get_all_cards_by_deck(deck_id: int, user_id: int = Depends(get_current_user_id)):
    cards = db.get_all_cards_by_deck(deck_id, user_id)
    return [card.__dict__ for card in cards]

@app.post("/cards")
def create_card(card_input: CardInput, user_id: int = Depends(get_current_user_id)):
    deck = db.get_deck_by_id(card_input.deck_id, user_id)
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")
    new_card = models.Card(card_input.front, card_input.back, card_input.deck_id)
    db.create_card(new_card)
    return new_card.__dict__

@app.post("/cards/{card_id}/rate")
def rate_card(card_id: int, rating_input: RatingInput, user_id: int = Depends(get_current_user_id)):
    rating = rating_input.rating
    card = db.get_card_by_id(card_id, user_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    updates = sm2.process_rating(card, rating)
    db.update_card_review(card_id, updates)
    return updates

@app.put("/cards/{card_id}")
def update_card(card_id: int, card_input: CardInput, user_id: int = Depends(get_current_user_id)):
    success = db.update_card(card_id, user_id, card_input.front, card_input.back)
    if not success:
        raise HTTPException(status_code=404, detail="Card not found")
    return {"updated": True}

@app.delete("/cards/{card_id}")
def delete_card(card_id: int, user_id: int = Depends(get_current_user_id)):
    success = db.delete_card(card_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Card not found")
    return {"deleted": True}


# --- Exam Sessions ---

@app.get("/exam-sessions/{deck_id}/status")
def exam_session_status(deck_id: int, user_id: int = Depends(get_current_user_id)):
    session = db.get_active_session(deck_id, user_id)
    return {"has_active_session": session is not None}

@app.post("/exam-sessions/{deck_id}/start")
def start_exam_session(deck_id: int, user_id: int = Depends(get_current_user_id)):
    new_session_id, cards = db.start_exam_session_tx(deck_id, user_id)
    return {"session_id": new_session_id, "cards": [card.__dict__ for card in cards]}

@app.post("/exam-sessions/{deck_id}/resume")
def resume_exam_session(deck_id: int, user_id: int = Depends(get_current_user_id)):
    session = db.get_active_session(deck_id, user_id)
    if session is None:
        raise HTTPException(status_code=404, detail="No active session for this deck")
    queue = db.get_session_queue(session.id)
    return {"session_id": session.id, "cards": [dict(row) for row in queue]}

@app.post("/exam-sessions/{session_id}/rate")
def rate_exam_card(session_id: int, rate_input: ExamRateInput, user_id: int = Depends(get_current_user_id)):
    result = db.rate_exam_card_tx(session_id, rate_input.card_id, rate_input.rating, user_id)
    if not result["ok"]:
        detail = {
            "session_not_found": "Session not found",
            "card_not_found": "Card not found",
        }[result["reason"]]
        raise HTTPException(status_code=404, detail=detail)
    return {
        "remaining": result["remaining"],
        "xp_awarded": result["xp_awarded"],
        **leveling.level_progress(result["xp"]),
    }


# --- Static Files (Frontend Mount) ---

FRONTEND_PATH = Path(__file__).resolve().parent / "frontend"
if not FRONTEND_PATH.exists():
    FRONTEND_PATH = Path(__file__).resolve().parent.parent / "frontend"

if FRONTEND_PATH.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_PATH), html=True), name="frontend")