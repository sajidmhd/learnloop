# LearnLoop 🔄

LearnLoop is a learning habit tracker tailored for micro-learning, spaced repetition, and course progress. It helps you establish learning habits, log sessions, auto-generate flashcards from your study notes, and review concepts using the standard **SuperMemo-2 (SM-2)** algorithm.

## Features

- **Habit Tracking**: Establish learning habits with specific estimates, starting dates, and categories (Programming, Language, Design, Soft Skills, Other).
- **Session Logger**: Track duration and notes. When notes are saved, the system parses definitions (`Concept: Definition`) or Q&As (`Q: ... A: ...`) to **automatically extract reviewable flashcards**.
- **Spaced Repetition (SM-2)**: Review flashcards and score your recall (0-5) to calculate next review intervals.
- **Learning Bookmarks**: Bookmark articles or YouTube videos, and directly launch logged sessions tied to them.
- **Analytics & Heatmap**: View a Github-style activity grid, peak focus hours, category splits, and memory retention ratings.
- **PDF Exporting**: Clean print layout stylesheet built-in to export logs, stats, and review sheets to physical prints or PDFs.
- **AI Recommendation Engine**: Smart heuristics analyzing your history to suggest the next micro-learning session.

---

## Tech Stack

- **Backend**: Python (FastAPI), SQLAlchemy ORM, SQLite database.
- **Frontend**: React (Vite), Vanilla CSS (High-fidelity dark theme, glassmorphism, responsive).
- **Authentication**: JWT token-based auth (PBKDF2-SHA256).

---

## Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js v18+ & npm

### 1. Backend Setup
Navigate to the root folder `d:\Learn loop`:

```bash
# Create virtual environment (already created)
python -m venv venv

# Activate virtual environment
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Windows (CMD):
.\venv\Scripts\activate.bat
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Seed the database (creates demo account, habits, history, and cards)
python backend/seed_data.py

# Start the API server
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

The backend API will be available at `http://127.0.0.1:8000`.

### 2. Frontend Setup
Open a new terminal in `d:\Learn loop\frontend`:

```bash
# Install packages
npm install

# Start Vite server
npm run dev
```

The frontend will be available at `http://localhost:5173/`.

---

## Demo Account
Use these credentials to log in and review the populated habits, streak heatmap, and active review deck right away:

- **Email**: `demo@learnloop.com`
- **Password**: `demopass`

---

## Environment Variables

The backend can be configured with the following env variable:
- `SECRET_KEY`: Override the fallback encryption secret key for JWT tokens.
