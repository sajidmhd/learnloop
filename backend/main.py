import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import models
import schemas
import crud
import auth
import ai_utils
from database import engine, get_db

# Create DB tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="LearnLoop API", version="1.0.0")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication Endpoints
@app.post("/api/auth/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.post("/api/auth/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.email, "user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}

# Alternative JSON login for raw fetch calls from frontend
@app.post("/api/auth/login-json", response_model=schemas.Token)
def login_json(user_credentials: schemas.UserCreate, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=user_credentials.email)
    if not user or not auth.verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    access_token = auth.create_access_token(data={"sub": user.email, "user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/auth/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


# Habits Endpoints
@app.get("/api/habits", response_model=List[schemas.HabitResponse])
def read_habits(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.get_habits(db, user_id=current_user.id)

@app.post("/api/habits", response_model=schemas.HabitResponse)
def create_habit(habit: schemas.HabitCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_habit(db, habit=habit, user_id=current_user.id)

@app.put("/api/habits/{habit_id}", response_model=schemas.HabitResponse)
def update_habit(habit_id: int, habit_update: schemas.HabitUpdate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    updated = crud.update_habit(db, habit_id=habit_id, habit_update=habit_update, user_id=current_user.id)
    if not updated:
        raise HTTPException(status_code=404, detail="Habit not found")
    return updated

@app.delete("/api/habits/{habit_id}")
def delete_habit(habit_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    success = crud.delete_habit(db, habit_id=habit_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Habit not found")
    return {"message": "Habit deleted successfully"}


# Study Sessions Endpoints
@app.get("/api/sessions", response_model=List[schemas.StudySessionResponse])
def read_sessions(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.get_sessions(db, user_id=current_user.id)

@app.post("/api/sessions", response_model=schemas.StudySessionResponse)
def create_session(session: schemas.StudySessionCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    # Create study session
    db_session = crud.create_session(db, session=session, user_id=current_user.id)
    
    # If a bookmark was linked, mark it completed
    if session.bookmark_id:
        crud.update_bookmark_status(db, bookmark_id=session.bookmark_id, is_completed=True, user_id=current_user.id)
        
    return db_session

# Summarize notes and generate flashcards
@app.post("/api/sessions/ai-flashcards", response_model=List[schemas.FlashcardResponse])
def generate_session_flashcards(
    payload: dict,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    topic = payload.get("topic", "General")
    notes = payload.get("notes", "")
    
    generated = ai_utils.generate_flashcards_from_notes(topic, notes)
    created_cards = []
    
    for card_data in generated:
        card_create = schemas.FlashcardCreate(
            topic=topic,
            front=card_data["front"],
            back=card_data["back"]
        )
        db_card = crud.create_flashcard(db, flashcard=card_create, user_id=current_user.id)
        created_cards.append(db_card)
        
    return created_cards


# Flashcards Endpoints
@app.get("/api/flashcards", response_model=List[schemas.FlashcardResponse])
def read_flashcards(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.get_flashcards(db, user_id=current_user.id)

@app.get("/api/flashcards/due", response_model=List[schemas.FlashcardResponse])
def read_due_flashcards(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.get_due_flashcards(db, user_id=current_user.id)

@app.post("/api/flashcards", response_model=schemas.FlashcardResponse)
def create_flashcard(flashcard: schemas.FlashcardCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_flashcard(db, flashcard=flashcard, user_id=current_user.id)

@app.post("/api/flashcards/{flashcard_id}/review", response_model=schemas.FlashcardResponse)
def review_card(flashcard_id: int, review: schemas.FlashcardReview, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    updated = crud.review_flashcard(db, flashcard_id=flashcard_id, rating=review.rating, user_id=current_user.id)
    if not updated:
        raise HTTPException(status_code=404, detail="Flashcard not found")
    return updated

@app.delete("/api/flashcards/{flashcard_id}")
def delete_flashcard(flashcard_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    success = crud.delete_flashcard(db, flashcard_id=flashcard_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Flashcard not found")
    return {"message": "Flashcard deleted successfully"}


# Bookmarks Endpoints
@app.get("/api/bookmarks", response_model=List[schemas.BookmarkResponse])
def read_bookmarks(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.get_bookmarks(db, user_id=current_user.id)

@app.post("/api/bookmarks", response_model=schemas.BookmarkResponse)
def create_bookmark(bookmark: schemas.BookmarkCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_bookmark(db, bookmark=bookmark, user_id=current_user.id)

@app.put("/api/bookmarks/{bookmark_id}/toggle", response_model=schemas.BookmarkResponse)
def toggle_bookmark(bookmark_id: int, payload: dict, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    is_completed = payload.get("is_completed", False)
    updated = crud.update_bookmark_status(db, bookmark_id=bookmark_id, is_completed=is_completed, user_id=current_user.id)
    if not updated:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return updated

@app.delete("/api/bookmarks/{bookmark_id}")
def delete_bookmark(bookmark_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    success = crud.delete_bookmark(db, bookmark_id=bookmark_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return {"message": "Bookmark deleted successfully"}


# AI Suggestion Endpoints
@app.get("/api/ai/suggest", response_model=schemas.AISuggestion)
def get_ai_suggestion(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    habits = crud.get_habits(db, user_id=current_user.id)
    sessions = crud.get_sessions(db, user_id=current_user.id)
    suggestion = ai_utils.suggest_next_session(habits, sessions)
    return suggestion


# Analytics & Dashboard Stats Endpoint
@app.get("/api/analytics/dashboard", response_model=schemas.DashboardStats)
def get_dashboard_stats(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(models.StudySession).filter(models.StudySession.user_id == current_user.id).all()
    habits = db.query(models.Habit).filter(models.Habit.user_id == current_user.id, models.Habit.is_active == True).all()
    flashcards = db.query(models.Flashcard).filter(models.Flashcard.user_id == current_user.id).all()

    # 1. Total hours and session count
    total_minutes = sum(s.duration_minutes for s in sessions)
    total_hours = round(total_minutes / 60.0, 1)
    total_sessions = len(sessions)

    # 2. Completed habits percentage (based on frequency requirements today / in last 7 days)
    completed_habits_count = 0
    today = datetime.datetime.utcnow().date()
    
    # Map sessions to habit topics for quick matching
    session_topics_today = set()
    session_topics_week = set()
    
    for s in sessions:
        days_ago = (today - s.timestamp.date()).days
        topic_lower = s.topic.lower().strip()
        if days_ago == 0:
            session_topics_today.add(topic_lower)
        if days_ago < 7:
            session_topics_week.add(topic_lower)

    for h in habits:
        h_topic = h.topic.lower().strip()
        if h.frequency == "daily":
            if h_topic in session_topics_today:
                completed_habits_count += 1
        elif h.frequency == "weekly":
            if h_topic in session_topics_week:
                completed_habits_count += 1

    completed_pct = 0.0
    if habits:
        completed_pct = round((completed_habits_count / len(habits)) * 100.0, 1)

    # 3. Streaks calculation
    session_dates = sorted(list(set(s.timestamp.date() for s in sessions)), reverse=True)
    current_streak = 0
    longest_streak = 0
    
    if session_dates:
        # Check if the user studied today or yesterday to continue current streak
        days_since_latest = (today - session_dates[0]).days
        if days_since_latest <= 1:
            current_streak = 1
            for k in range(len(session_dates) - 1):
                diff = (session_dates[k] - session_dates[k+1]).days
                if diff == 1:
                    current_streak += 1
                elif diff > 1:
                    break
        
        # Calculate longest streak
        temp_streak = 1
        longest_streak = 1
        # Traverse chronologically (ascending)
        session_dates_asc = sorted(list(session_dates))
        for k in range(len(session_dates_asc) - 1):
            diff = (session_dates_asc[k+1] - session_dates_asc[k]).days
            if diff == 1:
                temp_streak += 1
                if temp_streak > longest_streak:
                    longest_streak = temp_streak
            elif diff > 1:
                temp_streak = 1
    
    streaks = schemas.StreakStats(current_streak=current_streak, longest_streak=longest_streak)

    # 4. Category splits
    category_minutes = {"programming": 0, "language": 0, "design": 0, "soft skills": 0, "other": 0}
    category_counts = {"programming": 0, "language": 0, "design": 0, "soft skills": 0, "other": 0}

    # Helper to map topic to habit category
    habit_topic_to_category = {h.topic.lower().strip(): h.category for h in habits}
    
    for s in sessions:
        s_topic = s.topic.lower().strip()
        category = "other"
        
        # 1. Match against current active habits
        if s_topic in habit_topic_to_category:
            category = habit_topic_to_category[s_topic]
        # 2. Rule based fallback keywords
        elif any(kw in s_topic for kw in ["python", "js", "react", "html", "css", "code", "programming", "sql", "git", "c++", "java"]):
            category = "programming"
        elif any(kw in s_topic for kw in ["english", "spanish", "vocab", "grammar", "speak", "german", "french", "language"]):
            category = "language"
        elif any(kw in s_topic for kw in ["design", "ui", "ux", "figma", "color", "typography", "layout"]):
            category = "design"
        elif any(kw in s_topic for kw in ["speak", "communication", "time", "leader", "soft skills", "writing", "productivity"]):
            category = "soft skills"

        category_minutes[category] += s.duration_minutes
        category_counts[category] += 1

    category_split = [
        schemas.CategoryStats(
            category=cat,
            hours=round(mins / 60.0, 1),
            sessions_count=category_counts[cat]
        )
        for cat, mins in category_minutes.items()
    ]

    # 5. Best day / time
    days_map = {0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 4: "Friday", 5: "Saturday", 6: "Sunday"}
    sessions_by_day = [0] * 7
    sessions_by_hour = [0] * 24

    for s in sessions:
        weekday = s.timestamp.weekday()
        hour = s.timestamp.hour
        sessions_by_day[weekday] += 1
        sessions_by_hour[hour] += 1

    best_day = days_map[sessions_by_day.index(max(sessions_by_day))] if sessions else "N/A"
    
    max_hour = sessions_by_hour.index(max(sessions_by_hour)) if sessions else 0
    best_hour_str = f"{max_hour:02d}:00 - {((max_hour+1)%24):02d}:00" if sessions else "N/A"
    
    best_time = schemas.BestTimeStats(best_day=best_day, best_hour=best_hour_str)

    # 6. Spaced repetition retention score
    # Score based on ratio of flashcard easiness compared to standard initial 2.5
    if flashcards:
        avg_easiness = sum(f.easiness for f in flashcards) / len(flashcards)
        # 2.5 is the baseline. If user does well, easiness increases.
        # Let's normalize it to a percentage (e.g. 2.5 is 85%, max 100%)
        # Let's use a standard formula: min(100.0, (avg_easiness / 3.0) * 100.0)
        retention_score = round(min(100.0, (avg_easiness / 2.8) * 100.0), 1)
    else:
        retention_score = 100.0

    return schemas.DashboardStats(
        total_hours=total_hours,
        total_sessions=total_sessions,
        completed_habits_percentage=completed_pct,
        streaks=streaks,
        category_split=category_split,
        best_time=best_time,
        retention_score=retention_score
    )
