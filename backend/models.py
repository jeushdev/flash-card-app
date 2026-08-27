from datetime import date, timedelta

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
    def __init__(self, email, username, name, password_hash, id=None, created_on=None, xp=0, level=1):
        self.email = email
        self.username = username
        self.name = name
        self.password_hash = password_hash
        self.id = id
        self.created_on = created_on if created_on else date.today().isoformat()
        self.xp = xp
        self.level = level

class Course:
    def __init__(self, user_id, name, color="gray", id=None, created_on=None):
        self.user_id = user_id
        self.name = name
        self.color = color
        self.id = id
        self.created_on = created_on if created_on else date.today().isoformat()

class ExamSession:
    def __init__(self, user_id, deck_id, status, id=None, started_on=None, expires_on=None):
        self.user_id = user_id
        self.deck_id = deck_id
        self.status = status
        self.id = id
        self.started_on = started_on if started_on else date.today().isoformat()
        self.expires_on = expires_on if expires_on else (date.today() + timedelta(hours=24)).isoformat()

class ExamSessionCard:
    def __init__(self, session_id, card_id, position, id=None):
        self.session_id = session_id
        self.card_id = card_id
        self.position = position
        self.id = id