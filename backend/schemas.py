from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

# Token schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None

# Habit schemas
class HabitCreate(BaseModel):
    topic: str
    frequency: str  # "daily", "weekly"
    estimated_minutes: int
    start_date: str  # YYYY-MM-DD
    category: str    # "programming", "language", "design", "soft skills", "other"

class HabitUpdate(BaseModel):
    topic: Optional[str] = None
    frequency: Optional[str] = None
    estimated_minutes: Optional[int] = None
    category: Optional[str] = None
    is_active: Optional[bool] = None

class HabitResponse(BaseModel):
    id: int
    user_id: int
    topic: str
    frequency: str
    estimated_minutes: int
    start_date: str
    category: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Study Session schemas
class StudySessionCreate(BaseModel):
    topic: str
    duration_minutes: int
    notes: Optional[str] = None
    rating: Optional[int] = None # 1-5 evaluation
    habit_id: Optional[int] = None
    bookmark_id: Optional[int] = None

class StudySessionResponse(BaseModel):
    id: int
    user_id: int
    habit_id: Optional[int] = None
    topic: str
    duration_minutes: int
    notes: Optional[str] = None
    timestamp: datetime
    rating: Optional[int] = None
    bookmark_id: Optional[int] = None

    class Config:
        from_attributes = True

# Flashcard schemas
class FlashcardCreate(BaseModel):
    topic: str
    front: str
    back: str

class FlashcardResponse(BaseModel):
    id: int
    user_id: int
    topic: str
    front: str
    back: str
    easiness: float
    interval: int
    repetitions: int
    next_review_date: str
    created_at: datetime

    class Config:
        from_attributes = True

class FlashcardReview(BaseModel):
    rating: int  # 0 to 5 score for SM-2

# Bookmark schemas
class BookmarkCreate(BaseModel):
    title: str
    url: str
    type: str  # "youtube", "article", "other"

class BookmarkResponse(BaseModel):
    id: int
    user_id: int
    title: str
    url: str
    type: str
    is_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Combined Stats schemas
class CategoryStats(BaseModel):
    category: str
    hours: float
    sessions_count: int

class StreakStats(BaseModel):
    current_streak: int
    longest_streak: int

class BestTimeStats(BaseModel):
    best_day: str  # e.g., "Monday"
    best_hour: str # e.g., "18:00 - 19:00"

class DashboardStats(BaseModel):
    total_hours: float
    total_sessions: int
    completed_habits_percentage: float
    streaks: StreakStats
    category_split: List[CategoryStats]
    best_time: BestTimeStats
    retention_score: float # calculated from flashcards performance

# AI suggestions schema
class AISuggestion(BaseModel):
    topic: str
    reason: str
    estimated_minutes: int
    category: str
