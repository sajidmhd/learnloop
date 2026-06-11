import datetime
from fpdf import FPDF
import os

class PDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font('Helvetica', 'I', 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, 'LearnLoop Project Documentation', 0, 0, 'L')
            self.cell(0, 10, f'Page {self.page_no()}', 0, 1, 'R')
            self.ln(5)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font('Helvetica', 'I', 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, 'CONFIDENTIAL & PROPRIETARY - FOR EVALUATION PURPOSES', 0, 0, 'C')

def build_pdf():
    pdf = PDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Page 1: Cover Page
    pdf.add_page()
    pdf.set_fill_color(10, 11, 16) # Obsidian primary background
    pdf.rect(0, 0, 210, 297, 'F')
    
    pdf.set_text_color(255, 255, 255)
    pdf.set_font('Helvetica', 'B', 36)
    pdf.ln(80)
    pdf.cell(0, 15, 'LearnLoop', 0, 1, 'C')
    
    pdf.set_font('Helvetica', '', 14)
    pdf.set_text_color(99, 102, 241) # Indigo accent
    pdf.cell(0, 10, 'Micro-Learning Habit Tracker & Spaced Repetition', 0, 1, 'C')
    
    pdf.ln(100)
    pdf.set_font('Helvetica', 'I', 10)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 5, 'PROJECT DOCUMENTATION & SYSTEM ARCHITECTURE', 0, 1, 'C')
    pdf.cell(0, 5, 'Date: June 11, 2026', 0, 1, 'C')

    # Page 2: Table of Contents & Intro
    pdf.add_page()
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', 'B', 20)
    pdf.cell(0, 15, '1. Project Overview & Features', 0, 1, 'L')
    pdf.ln(5)
    
    pdf.set_font('Helvetica', '', 11)
    overview_text = (
        "LearnLoop is a production-ready web application designed for micro-learning, "
        "spaced repetition, and learning habit tracking. The product enables users to establish "
        "sustainable daily and weekly learning streaks, log individual micro-learning sessions "
        "with comprehensive text notes, and convert those notes into reviewable flashcards. "
        "The flashcard scheduling system is governed by the SuperMemo-2 (SM-2) algorithm, "
        "calculating optimal review intervals dynamically based on user retention scores."
    )
    pdf.multi_cell(0, 6, overview_text)
    pdf.ln(5)
    
    features = [
        "Create learning habits: Set specific schedules, estimated durations, and categorizations.",
        "Detailed session logs: Track learning details, notes, and retention ratings.",
        "Automatic flashcard generator: Scans study notes for concepts and Q&A to auto-create review cards.",
        "Spaced Repetition (SM-2): Reviews cards and adjusts next review dates to optimize retention.",
        "Analytics Dashboard: Visual representation of streaks, category splits, and peak study times.",
        "PDF Report Exporting: Clean print layout utility to export study history natively to paper/PDF."
    ]
    
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 8, 'Key System Features:', 0, 1, 'L')
    pdf.set_font('Helvetica', '', 11)
    for f in features:
        pdf.multi_cell(0, 6, f"  * {f}")
        pdf.ln(1)
    
    # Page 3: System Architecture & Schemas
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 20)
    pdf.cell(0, 15, '2. Tech Stack & Database Schema', 0, 1, 'L')
    pdf.ln(5)
    
    pdf.set_font('Helvetica', '', 11)
    tech_stack = (
        "The system uses a decoupled frontend-backend architecture to ensure scalability:\n"
        "  - Backend: FastAPI (Python 3.11) with Uvicorn server.\n"
        "  - Database: SQLite with SQLAlchemy ORM.\n"
        "  - Authentication: JWT (JSON Web Tokens) with PBKDF2-SHA256 password hashing.\n"
        "  - Frontend: React (Vite) styled with Vanilla CSS (Obsidian Glassmorphism theme)."
    )
    pdf.multi_cell(0, 6, tech_stack)
    pdf.ln(10)
    
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, 'Database Entities & Columns', 0, 1, 'L')
    pdf.ln(2)
    
    tables = [
        ("User", "id (PK, Integer), email (Unique, String), hashed_password (String), created_at (DateTime)"),
        ("Habit", "id (PK, Integer), user_id (FK, User), topic (String), frequency (String), estimated_minutes (Integer), start_date (String), category (String), is_active (Boolean)"),
        ("StudySession", "id (PK, Integer), user_id (FK, User), habit_id (FK, Habit, Nullable), topic (String), duration_minutes (Integer), notes (Text), timestamp (DateTime), rating (Integer), bookmark_id (FK, Bookmark, Nullable)"),
        ("Flashcard", "id (PK, Integer), user_id (FK, User), topic (String), front (Text), back (Text), easiness (Float), interval (Integer), repetitions (Integer), next_review_date (String)"),
        ("Bookmark", "id (PK, Integer), user_id (FK, User), title (String), url (String), type (String), is_completed (Boolean)")
    ]
    
    for table_name, schema in tables:
        pdf.set_font('Helvetica', 'B', 11)
        pdf.write(6, f"  - {table_name}: ")
        pdf.set_font('Helvetica', '', 11)
        pdf.write(6, f"{schema}\n")
        pdf.ln(2)

    # Page 4: Spaced Repetition (SM-2) & Notes Summarizer
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 20)
    pdf.cell(0, 15, '3. Algorithms & Business Logic', 0, 1, 'L')
    pdf.ln(5)
    
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, 'SuperMemo-2 (SM-2) Spaced Repetition', 0, 1, 'L')
    pdf.set_font('Helvetica', '', 11)
    sm2_text = (
        "The spacing algorithm reschedules flashcards based on the user's recall rating q (0 to 5):\n"
        "  - If q >= 3 (Successful recall):\n"
        "      - If repetitions = 0: interval = 1 day\n"
        "      - If repetitions = 1: interval = 6 days\n"
        "      - If repetitions > 1: interval = interval * easiness\n"
        "      - Increment repetitions by 1.\n"
        "  - If q < 3 (Failed recall):\n"
        "      - Reset repetitions = 0, interval = 1 day.\n"
        "  - Easiness Factor (EF) is updated using the formula:\n"
        "      EF = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)), clamped to a minimum of 1.3."
    )
    pdf.multi_cell(0, 6, sm2_text)
    pdf.ln(10)
    
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, 'Heuristic AI Notes Summarizer', 0, 1, 'L')
    pdf.set_font('Helvetica', '', 11)
    summarizer_text = (
        "The backend automatically parses logged session notes for learning concepts:\n"
        "  1. Q&A Blocks: Looks for lines starting with 'Q:' and matches them with 'A:' lines.\n"
        "  2. Colon Splits: Looks for 'Concept: Definition' structures.\n"
        "  3. Dash Splits: Looks for list items or bullet points with '- ' or ' = '.\n"
        "  4. Fallback Summary: If no matching structures are found, it summarizes the notes "
        "into a generic review card based on the session topic."
    )
    pdf.multi_cell(0, 6, summarizer_text)

    # Page 5: Setup & Verification Guide
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 20)
    pdf.cell(0, 15, '4. Setup & Deployment Guide', 0, 1, 'L')
    pdf.ln(5)
    
    setup_text = (
        "Follow these steps to run the application on a new system:\n\n"
        "1. Create and Activate Virtual Environment:\n"
        "   - Windows: python -m venv venv && .\\venv\\Scripts\\Activate.ps1\n"
        "   - macOS/Linux: python -m venv venv && source venv/bin/activate\n\n"
        "2. Install Dependencies & Seed:\n"
        "   - pip install -r backend/requirements.txt\n"
        "   - python backend/seed_data.py (Seeds user demo@learnloop.com / demopass)\n\n"
        "3. Start servers:\n"
        "   - Backend: python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload\n"
        "   - Frontend: cd frontend && npm install && npm run dev\n\n"
        "4. E2E Verification:\n"
        "   - Run unit tests: python backend/verify_backend.py\n"
        "   - Open frontend: http://localhost:5173"
    )
    pdf.set_font('Courier', '', 10)
    pdf.multi_cell(0, 5, setup_text)
    
    # Save the PDF to the root directory
    pdf.output('d:\\Learn loop\\Project_Documentation.pdf')
    print("PDF generated successfully.")

if __name__ == '__main__':
    build_pdf()
