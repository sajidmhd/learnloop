import datetime
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
from auth import get_password_hash

def seed():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Check if demo user already exists
        demo_user = db.query(models.User).filter(models.User.email == "demo@learnloop.com").first()
        if demo_user:
            print("Database already seeded.")
            return

        print("Seeding database...")
        # 1. Create Demo User
        hashed_pwd = get_password_hash("demopass")
        user = models.User(email="demo@learnloop.com", hashed_password=hashed_pwd)
        db.add(user)
        db.commit()
        db.refresh(user)

        # 2. Create Habits
        habit_react = models.Habit(
            user_id=user.id,
            topic="React Hooks",
            frequency="daily",
            estimated_minutes=15,
            start_date="2026-06-01",
            category="programming",
            is_active=True
        )
        habit_spanish = models.Habit(
            user_id=user.id,
            topic="Spanish Vocabulary",
            frequency="daily",
            estimated_minutes=10,
            start_date="2026-06-01",
            category="language",
            is_active=True
        )
        habit_figma = models.Habit(
            user_id=user.id,
            topic="Figma Auto Layout",
            frequency="weekly",
            estimated_minutes=30,
            start_date="2026-06-01",
            category="design",
            is_active=True
        )
        habit_speaking = models.Habit(
            user_id=user.id,
            topic="Public Speaking",
            frequency="weekly",
            estimated_minutes=20,
            start_date="2026-06-01",
            category="soft skills",
            is_active=True
        )
        db.add_all([habit_react, habit_spanish, habit_figma, habit_speaking])
        db.commit()

        # 3. Create Bookmarks
        bm_react = models.Bookmark(
            user_id=user.id,
            title="React Hooks Tutorial Video",
            url="https://www.youtube.com/watch?v=dpw9EHDh2bM",
            type="youtube",
            is_completed=False
        )
        bm_closures = models.Bookmark(
            user_id=user.id,
            title="MDN Web Docs: JS Closures",
            url="https://developer.mozilla.org/en-US/docs/Web/JavaScript/Closures",
            type="article",
            is_completed=True
        )
        bm_figma = models.Bookmark(
            user_id=user.id,
            title="Figma Auto Layout Design Guide",
            url="https://www.youtube.com/watch?v=T_7_fB1H1d8",
            type="youtube",
            is_completed=False
        )
        db.add_all([bm_react, bm_closures, bm_figma])
        db.commit()

        # 4. Create Historical Study Sessions (to generate streaks and heatmap activity)
        today = datetime.datetime.utcnow().date()
        sessions = []
        
        # Log sessions for consecutive days to form a streak (e.g. last 8 days)
        for i in range(8, -1, -1):
            session_date = today - datetime.timedelta(days=i)
            # Create datetime at 6:30 PM (18:30)
            session_datetime = datetime.datetime.combine(session_date, datetime.time(18, 30))
            
            if i % 2 == 0:
                # React Hooks session
                sessions.append(models.StudySession(
                    user_id=user.id,
                    habit_id=habit_react.id,
                    topic="React Hooks",
                    duration_minutes=15,
                    notes="Focused on useEffect dependency arrays.\nQ: What is a dependency array?\nA: An array of variables that trigger the effect callback on change.",
                    timestamp=session_datetime,
                    rating=4
                ))
            else:
                # Spanish session
                sessions.append(models.StudySession(
                    user_id=user.id,
                    habit_id=habit_spanish.id,
                    topic="Spanish Vocabulary",
                    duration_minutes=10,
                    notes="Reviewed verbs like tener, querer, poder.\nTener - To have\nQuerer - To want\nPoder - To be able to",
                    timestamp=session_datetime,
                    rating=5
                ))

        # Add a design session from last week
        sessions.append(models.StudySession(
            user_id=user.id,
            habit_id=habit_figma.id,
            topic="Figma Auto Layout",
            duration_minutes=35,
            notes="Auto Layout: A frame property that lets you create dynamic UI components.\nSpacing = vertical or horizontal spacing.",
            timestamp=datetime.datetime.combine(today - datetime.timedelta(days=4), datetime.time(14, 0)),
            rating=5,
            bookmark_id=bm_closures.id
        ))

        db.add_all(sessions)
        db.commit()

        # 5. Create Flashcards (some due today, some tomorrow)
        today_str = today.strftime("%Y-%m-%d")
        tomorrow_str = (today + datetime.timedelta(days=1)).strftime("%Y-%m-%d")

        card1 = models.Flashcard(
            user_id=user.id,
            topic="React Hooks",
            front="What is the useMemo hook?",
            back="Returns a memoized value. It only recalculates the memoized value when one of the dependencies has changed.",
            easiness=2.6,
            interval=1,
            repetitions=1,
            next_review_date=today_str
        )
        card2 = models.Flashcard(
            user_id=user.id,
            topic="Spanish Vocabulary",
            front="How do you say 'Thank you very much' in Spanish?",
            back="Muchas gracias",
            easiness=2.5,
            interval=1,
            repetitions=0,
            next_review_date=today_str
        )
        card3 = models.Flashcard(
            user_id=user.id,
            topic="JavaScript Closures",
            front="What is the definition of 'Closure'?",
            back="A closure is the combination of a function bundled together with references to its surrounding state.",
            easiness=2.4,
            interval=1,
            repetitions=2,
            next_review_date=today_str
        )
        card4 = models.Flashcard(
            user_id=user.id,
            topic="Figma Auto Layout",
            front="What is the definition of 'Auto Layout'?",
            back="A property you can add to frames that lets you create dynamic components that size to fit their children.",
            easiness=2.5,
            interval=6,
            repetitions=1,
            next_review_date=tomorrow_str
        )
        db.add_all([card1, card2, card3, card4])
        db.commit()

        print("Database seeded successfully!")
        print("Demo Account:")
        print("  Email: demo@learnloop.com")
        print("  Password: demopass")

    except Exception as e:
        print("Failed to seed database:", e)
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
