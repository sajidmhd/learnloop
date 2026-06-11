from datetime import datetime, timedelta, date
from sqlalchemy.orm import Session
import models
import schemas
from auth import get_password_hash
from ai_utils import run_sm2

# User CRUD
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_pwd = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_pwd)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Habit CRUD
def get_habits(db: Session, user_id: int):
    return db.query(models.Habit).filter(models.Habit.user_id == user_id).all()

def create_habit(db: Session, habit: schemas.HabitCreate, user_id: int):
    db_habit = models.Habit(**habit.dict(), user_id=user_id)
    db.add(db_habit)
    db.commit()
    db.refresh(db_habit)
    return db_habit

def update_habit(db: Session, habit_id: int, habit_update: schemas.HabitUpdate, user_id: int):
    db_habit = db.query(models.Habit).filter(models.Habit.id == habit_id, models.Habit.user_id == user_id).first()
    if not db_habit:
        return None
    for key, value in habit_update.dict(exclude_unset=True).items():
        setattr(db_habit, key, value)
    db.commit()
    db.refresh(db_habit)
    return db_habit

def delete_habit(db: Session, habit_id: int, user_id: int):
    db_habit = db.query(models.Habit).filter(models.Habit.id == habit_id, models.Habit.user_id == user_id).first()
    if not db_habit:
        return False
    db.delete(db_habit)
    db.commit()
    return True

# Session CRUD
def get_sessions(db: Session, user_id: int):
    return db.query(models.StudySession).filter(models.StudySession.user_id == user_id).order_by(models.StudySession.timestamp.desc()).all()

def create_session(db: Session, session: schemas.StudySessionCreate, user_id: int):
    db_session = models.StudySession(**session.dict(), user_id=user_id)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

# Flashcard CRUD
def get_flashcards(db: Session, user_id: int):
    return db.query(models.Flashcard).filter(models.Flashcard.user_id == user_id).all()

def get_due_flashcards(db: Session, user_id: int):
    today_str = date.today().strftime("%Y-%m-%d")
    return db.query(models.Flashcard).filter(
        models.Flashcard.user_id == user_id,
        models.Flashcard.next_review_date <= today_str
    ).all()

def create_flashcard(db: Session, flashcard: schemas.FlashcardCreate, user_id: int):
    today_str = date.today().strftime("%Y-%m-%d")
    db_card = models.Flashcard(
        **flashcard.dict(),
        user_id=user_id,
        easiness=2.5,
        interval=1,
        repetitions=0,
        next_review_date=today_str
    )
    db.add(db_card)
    db.commit()
    db.refresh(db_card)
    return db_card

def review_flashcard(db: Session, flashcard_id: int, rating: int, user_id: int):
    db_card = db.query(models.Flashcard).filter(models.Flashcard.id == flashcard_id, models.Flashcard.user_id == user_id).first()
    if not db_card:
        return None
    
    # Run SM-2 algorithm
    sm2_results = run_sm2(rating, db_card.easiness, db_card.interval, db_card.repetitions)
    
    db_card.easiness = sm2_results["easiness"]
    db_card.interval = sm2_results["interval"]
    db_card.repetitions = sm2_results["repetitions"]
    db_card.next_review_date = sm2_results["next_review_date"]
    
    db.commit()
    db.refresh(db_card)
    return db_card

def delete_flashcard(db: Session, flashcard_id: int, user_id: int):
    db_card = db.query(models.Flashcard).filter(models.Flashcard.id == flashcard_id, models.Flashcard.user_id == user_id).first()
    if not db_card:
        return False
    db.delete(db_card)
    db.commit()
    return True

# Bookmark CRUD
def get_bookmarks(db: Session, user_id: int):
    return db.query(models.Bookmark).filter(models.Bookmark.user_id == user_id).order_by(models.Bookmark.created_at.desc()).all()

def create_bookmark(db: Session, bookmark: schemas.BookmarkCreate, user_id: int):
    db_bookmark = models.Bookmark(**bookmark.dict(), user_id=user_id)
    db.add(db_bookmark)
    db.commit()
    db.refresh(db_bookmark)
    return db_bookmark

def update_bookmark_status(db: Session, bookmark_id: int, is_completed: bool, user_id: int):
    db_bookmark = db.query(models.Bookmark).filter(models.Bookmark.id == bookmark_id, models.Bookmark.user_id == user_id).first()
    if not db_bookmark:
        return None
    db_bookmark.is_completed = is_completed
    db.commit()
    db.refresh(db_bookmark)
    return db_bookmark

def delete_bookmark(db: Session, bookmark_id: int, user_id: int):
    db_bookmark = db.query(models.Bookmark).filter(models.Bookmark.id == bookmark_id, models.Bookmark.user_id == user_id).first()
    if not db_bookmark:
        return False
    db.delete(db_bookmark)
    db.commit()
    return True
