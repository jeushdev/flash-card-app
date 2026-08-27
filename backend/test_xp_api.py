"""HTTP-level regression tests for the XP / leveling feature.

These run against the real ``DATABASE_URL`` (the project has no separate test
database). Each test spins up a throwaway user whose email is prefixed
``xptest_`` and deletes it — along with its deck and cards — on teardown.

Run from the ``backend/`` directory:  python -m pytest test_xp_api.py -q
"""
import os
import time

import psycopg2
import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient

import main
import database as db
import leveling

load_dotenv()
client = TestClient(main.app)


@pytest.fixture
def account():
    """A fresh user with one deck and two brand-new (Unfamiliar) cards."""
    email = f"xptest_{int(time.time() * 1000)}@example.com"
    pw = "password123"
    r = client.post("/signup", json={"email": email, "username": email, "name": "XP Test", "password": pw})
    assert r.status_code == 200, r.text
    token = client.post("/login", json={"email": email, "password": pw}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    user = db.get_user_by_email(email)
    client.post("/decks", json={"name": "XP Test Deck"}, headers=headers)
    deck_id = next(d["id"] for d in db.get_all_decks(user.id) if d["name"] == "XP Test Deck")
    for i in range(2):
        client.post("/cards", json={"deck_id": deck_id, "front": f"q{i}", "back": f"a{i}"}, headers=headers)
    card_ids = [c.id for c in db.get_all_cards_by_deck(deck_id, user.id)]

    yield {"headers": headers, "user_id": user.id, "email": email, "deck_id": deck_id, "card_ids": card_ids}

    for cid in card_ids:
        db.delete_card(cid, user.id)
    db.delete_deck(deck_id, user.id)
    with psycopg2.connect(os.getenv("DATABASE_URL")) as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE email = %s", (email,))
        conn.commit()


def test_me_shape_and_starting_values(account):
    body = client.get("/me", headers=account["headers"]).json()
    assert set(body) == {
        "username", "name", "xp", "level",
        "xp_into_level", "xp_for_next_level", "next_level_xp",
    }
    assert body["xp"] == 0
    assert body["level"] == 1
    assert body["xp_into_level"] == 0
    assert body["xp_for_next_level"] == 50


def test_me_requires_auth():
    assert client.get("/me").status_code in (401, 422)


def test_decks_carry_mastery_fraction(account):
    decks = client.get("/decks", headers=account["headers"]).json()
    assert decks, "expected at least the test deck"
    for d in decks:
        assert "mastery" in d
        assert 0.0 <= d["mastery"] <= 1.0

    # Rate one of the two cards Mastered -> that deck is half mastered.
    sid = client.post(f"/exam-sessions/{account['deck_id']}/start", headers=account["headers"]).json()["session_id"]
    client.post(
        f"/exam-sessions/{sid}/rate",
        json={"card_id": account["card_ids"][0], "rating": "Mastered"},
        headers=account["headers"],
    )
    deck = next(d for d in client.get("/decks", headers=account["headers"]).json() if d["id"] == account["deck_id"])
    assert deck["mastery"] == 0.5


def test_rate_response_carries_full_progress(account):
    sid = client.post(f"/exam-sessions/{account['deck_id']}/start", headers=account["headers"]).json()["session_id"]
    body = client.post(
        f"/exam-sessions/{sid}/rate",
        json={"card_id": account["card_ids"][0], "rating": "Okay"},
        headers=account["headers"],
    ).json()
    for key in ("remaining", "xp_awarded", "xp", "level", "xp_into_level", "xp_for_next_level", "next_level_xp"):
        assert key in body
    # Unfamiliar -> Okay = BASE_XP (2) + 2 rungs * 5 = 12
    assert body["xp_awarded"] == 12
    assert body["xp"] == 12
    assert body["level"] == leveling.level_for_xp(12)
    assert 0 <= body["xp_into_level"] < body["xp_for_next_level"]


def test_xp_accumulates_and_session_bonus_applies(account):
    sid = client.post(f"/exam-sessions/{account['deck_id']}/start", headers=account["headers"]).json()["session_id"]
    h = account["headers"]

    r1 = client.post(f"/exam-sessions/{sid}/rate", json={"card_id": account["card_ids"][0], "rating": "Mastered"}, headers=h).json()
    assert r1["xp_awarded"] == 22          # Unfamiliar -> Mastered
    assert r1["xp"] == 22
    assert r1["remaining"] == 1

    r2 = client.post(f"/exam-sessions/{sid}/rate", json={"card_id": account["card_ids"][1], "rating": "Mastered"}, headers=h).json()
    assert r2["remaining"] == 0
    # last card: 22 + completion bonus (deck fully Mastered -> 15 + round(35 * 1.0) = 50)
    assert r2["xp_awarded"] == 72
    assert r2["xp"] == 94
    assert r2["level"] == leveling.level_for_xp(94) == 2

    me = client.get("/me", headers=h).json()
    assert me["xp"] == 94
    assert me["level"] == 2
