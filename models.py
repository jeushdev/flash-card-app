class Card:
    def __init__(self, front, back, deck_id, rating, repetitions, ease_factor, interval_days, last_reviewed, next_review_date, id = None ):
        self.front = front
        self.back = back
        self.deck_id = deck_id
        self.rating = rating
        self.repetitions = repetitions
        self.ease_factor = ease_factor
        self.interval_days = interval_days
        self.last_reviewed = last_reviewed
        self.next_review_date = next_review_date
        self.id = id

class Deck:
    def __init__(self, name, course, created_on, last_opened, id = None):
        self.name = name
        self.course = course
        self.created_on = created_on
        self.last_opened = last_opened
        self.id = id