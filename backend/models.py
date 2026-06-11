import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    habits = relationship("Habit", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship("StudySession", back_populates="user", cascade="all, delete-orphan")
    flashcards = relationship("Flashcard", back_populates="user", cascade="all, delete-orphan")
    bookmarks = relationship("Bookmark", back_populates="user", cascade="all, delete-orphan")


class Habit(Base):
    __tablename__ = "habits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic = Column(String, nullable=False)
    frequency = Column(String, nullable=False) # "daily", "weekly"
    estimated_minutes = Column(Integer, nullable=False)
    start_date = Column(String, nullable=False) # e.g. "2026-06-11"
    category = Column(String, nullable=False) # "programming", "language", "design", "soft skills", "other"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="habits")
    sessions = relationship("StudySession", back_populates="habit")


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=True)
    topic = Column(String, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    rating = Column(Integer, nullable=True) # 1-5 for spaced repetition review (if tied directly)
    bookmark_id = Column(Integer, ForeignKey("bookmarks.id"), nullable=True)

    user = relationship("User", back_populates="sessions")
    habit = relationship("Habit", back_populates="sessions")
    bookmark = relationship("Bookmark", back_populates="sessions")


class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic = Column(String, nullable=False)
    front = Column(Text, nullable=False)
    back = Column(Text, nullable=False)
    
    # SM-2 Spaced Repetition Parameters
    easiness = Column(Float, default=2.5)
    interval = Column(Integer, default=1) # in days
    repetitions = Column(Integer, default=0)
    next_review_date = Column(String, nullable=False) # e.g. "2026-06-12"
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="flashcards")


class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    type = Column(String, nullable=False) # "youtube", "article", "other"
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="bookmarks")
    sessions = relationship("StudySession", back_populates="bookmark")
