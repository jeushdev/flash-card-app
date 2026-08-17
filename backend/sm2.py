from models import Card
from datetime import date, timedelta
import database as db

QUALITY_MAP = {
    "Forgotten": 1,
    "Okay": 2,
    "Familiar": 3,
    "Mastered": 5
}

def get_quality(rating_text):
    return QUALITY_MAP[rating_text]

def calculate_ease_factor(ease_factor, quality):
    EF_new = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    return max(EF_new, 1.3)

def calculate_repetitions(repetitions, quality):
    if quality < 3: 
        repetitions = 0
    else: 
        repetitions += 1
    return repetitions

def calculate_interval(repetitions, ease_factor, previous_interval):
    if repetitions == 1:
        return 1
    elif repetitions == 2:
        return 6
    elif repetitions > 2:
        return round(previous_interval * ease_factor)
    else:
        return 1

def process_rating(card, rating):
    today = date.today()
    quality = get_quality(rating)
    new_ef = calculate_ease_factor(card.ease_factor, quality)
    new_repetitions = calculate_repetitions(card.repetitions, quality)
    new_interval = calculate_interval(new_repetitions, new_ef, card.interval_days)
    new_next_review_date = (today + timedelta(days=new_interval)).isoformat()



    return {"rating": rating, "ease_factor": new_ef, "repetitions": new_repetitions, "interval_days": new_interval, "next_review_date": new_next_review_date, "last_reviewed": today.isoformat()}
