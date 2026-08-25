# flash-card-app

Problem
Existing flashcard apps (Anki, Quizlet, etc.) already do spaced repetition well — that's not the gap. The gap is mine: I want to build the scheduling algorithm myself, from scratch, as practice on real algorithmic problem-solving rather than tutorial-following, and end up with a tool I'll actually use to study once classes resume — and a portfolio piece that shows I can take a project from idea through to a working, well-structured system.

Goal
- To create a spaced repetition app that will help me perform active recall for reviewing purposes.'
- To improve python, OOP, SQL, Networking skills.
- To learn proper project building process and improve documentation skills.

Features
Version 1.1
- Be able to create flashcards manually by inputting a question/definition then answer/term on the other side.
- Be able to rate if Unfamilliar/Forgotten/Familliar/Mastered and implement an algorithm to show and repeat base on the rating.
- Be able to create decks and categorize flashcards.
- Be able to delete/modify flashcards and decks.

Version 2.1
- Leveling System where each time i complete a deck i get xp and level up.
- CSV input can be taken and automatically made to flashcard.
- Hosted online to be able to use in another device.
- Implement an offline version to be able to use when internet is not available.

Tech Stack
Python - FastAPI - SQLlite

Data Structure

Table Name: Cards
Columns:
front - the question/definition text
back - the answer/term text
deck_id - which deck this card belongs to
rating - last recall rating: Unfamiliar/Forgotten/Familiar/Mastered (the input you pick during review)
repetitions - number of consecutive successful recalls in a row (SM-2's n)
ease_factor - decimal value representing how easy this card is for you, starts at 2.5 and adjusts per review (SM-2's EF)
interval_days - number of days until the next review (SM-2's I)
last_reviewed - date of the most recent review
next_review_date - last_reviewed + interval; the date the card becomes due

Table Name: Decks
name - name of the deck
course - course of the deck
created_on - date of it's creation
last_opened - date of when it was last opened

Algorithm

I'll be using SM-2 Algorithm to calculate optimal review intervals for flashcards to maximize long-term retention while minimizing overall study time.

success_rep will be the repetitions(n)
status will be ease factor(ef)
next_review_date will be interval(i)


## Status

v1 complete. Built: flashcard CRUD, due-today queue, rating +
SM-2 scheduling, FastAPI + browser frontend, decks with
filtering, exam mode (session-local pass/requeue). Delete/modify
(originally scoped as v1) deferred — not needed yet.

## Version 2.1 (updated)
- Rating history log
- Delete/modify flashcards and decks
- Multi-user authentication + real user accounts
- Migrate from SQLite to a hosted database (Supabase/Postgres)
- Deploy online
- XP/leveling system
- CSV import
- Offline-capable version