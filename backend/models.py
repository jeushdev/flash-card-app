from datetime import date

class Card:
    def __init__(self, front, back, deck_id = 0, rating = "Unfamilliar", repetitions = 0, ease_factor = 2.5, interval_days = 0, last_reviewed = None, next_review_date = None, id = None ):
        self.front = front
        self.back = back
        self.deck_id = deck_id
        self.rating = rating
        self.repetitions = repetitions
        self.ease_factor = ease_factor
        self.interval_days = interval_days
        self.last_reviewed = last_reviewed
        self.next_review_date = next_review_date if next_review_date else date.today().isoformat()
        self.id = id
        
class Deck:
    def __init__(self, name, course_id = None, created_on = None, last_opened = None, id = None):
        self.name = name
        self.course_id = course_id
        self.created_on = created_on if created_on else date.today().isoformat()
        self.last_opened = last_opened 
        self.id = id

class User:
    def __init__(self, email, username, name, password_hash, id=None, created_on=None):
        self.email = email
        self.username = username
        self.name = name
        self.password_hash = password_hash
        self.id = id
        self.created_on = created_on if created_on else date.today().isoformat()

class Course:
    def __init__(self, user_id, name, id=None, created_on=None ):
        self.user_id = user_id
        self.name = name
        self.id = id
        self.created_on = created_on if created_on else date.today().isoformat()
        