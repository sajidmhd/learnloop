import datetime
import re
from typing import List, Dict, Any, Optional

def run_sm2(q: int, easiness: float, interval: int, repetitions: int) -> Dict[str, Any]:
    """
    SuperMemo-2 (SM-2) Spaced Repetition Algorithm.
    q: quality of response (0-5)
    easiness: easiness factor (EF), default 2.5
    interval: current interval in days, default 1
    repetitions: number of consecutive successful repetitions, default 0
    """
    # Clamp q between 0 and 5
    q = max(0, min(5, q))

    if q >= 3:
        if repetitions == 0:
            new_interval = 1
        elif repetitions == 1:
            new_interval = 6
        else:
            new_interval = int(round(interval * easiness))
        
        new_repetitions = repetitions + 1
    else:
        new_interval = 1
        new_repetitions = 0

    # Calculate new easiness factor
    new_easiness = easiness + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    # Easiness factor cannot go below 1.3
    new_easiness = max(1.3, new_easiness)

    # Calculate next review date
    today = datetime.date.today()
    next_review_date = today + datetime.timedelta(days=new_interval)

    return {
        "easiness": round(new_easiness, 2),
        "interval": new_interval,
        "repetitions": new_repetitions,
        "next_review_date": next_review_date.strftime("%Y-%m-%d")
    }


def generate_flashcards_from_notes(topic: str, notes: str) -> List[Dict[str, str]]:
    """
    Heuristically extracts key concepts/questions from session notes to generate flashcards.
    Supports structures like:
    - Q: Question / A: Answer
    - Concept: Definition
    - Term - Definition
    - Key questions or bullet points
    """
    flashcards = []
    if not notes or not notes.strip():
        return flashcards

    # Split notes into lines
    lines = [line.strip() for line in notes.split("\n") if line.strip()]
    matched_indices = set()

    # 1. Look for Q: and A: pairs
    i = 0
    while i < len(lines):
        if i in matched_indices:
            i += 1
            continue
            
        line = lines[i]
        q_match = re.match(r'^(?:[qQ]:\s*|Question:\s*)(.+)$', line, re.IGNORECASE)
        if q_match:
            front = q_match.group(1)
            back = ""
            # Look for corresponding A: in the next few lines
            j = i + 1
            while j < len(lines) and j < i + 4:
                if j in matched_indices:
                    j += 1
                    continue
                a_match = re.match(r'^(?:[aA]:\s*|Answer:\s*)(.+)$', lines[j], re.IGNORECASE)
                if a_match:
                    back = a_match.group(1)
                    matched_indices.add(i)
                    matched_indices.add(j)
                    i = j  # Skip forward to the answer line
                    break
                j += 1
            if front and back:
                flashcards.append({"front": front.strip(), "back": back.strip()})
                i += 1
                continue
        i += 1

    # 2. Look for Concept: Definition or Term - Definition on unmatched lines
    for idx, line in enumerate(lines):
        if idx in matched_indices:
            continue

        # Look for colon separator (e.g., "Closure: A function that retains access...")
        # Make sure it's not a URL
        if ":" in line and not line.startswith("http"):
            parts = line.split(":", 1)
            front = parts[0].strip()
            back = parts[1].strip()
            # Ensure front is not too long (a concept is usually under 8 words) and back has content
            if 0 < len(front.split()) <= 8 and len(back) > 5:
                flashcards.append({"front": f"What is the definition of '{front}'?", "back": back})
                matched_indices.add(idx)
                continue

        # Look for " - " or " = " separator
        for sep in [" - ", " = "]:
            if sep in line:
                parts = line.split(sep, 1)
                front = parts[0].strip()
                back = parts[1].strip()
                # Clean up list bullet points from front
                front = re.sub(r'^[\-\*\+\u2022]\s*', '', front).strip()
                if 0 < len(front.split()) <= 8 and len(back) > 5:
                    flashcards.append({"front": f"Explain '{front}':", "back": back})
                    matched_indices.add(idx)
                    break

    # 3. Fallback: If no structured pairs were found at all
    if not flashcards:
        # Create a flashcard representing a general summary of the notes for this topic
        clean_notes = re.sub(r'[\s\n\r]+', ' ', notes).strip()
        if len(clean_notes) > 15:
            flashcards.append({
                "front": f"Summarize key learnings from the session: {topic}",
                "back": clean_notes if len(clean_notes) <= 250 else clean_notes[:247] + "..."
            })

    return flashcards


def suggest_next_session(habits: List[Any], sessions: List[Any]) -> Dict[str, Any]:
    """
    Analyzes habits and past sessions to suggest the next micro-learning session.
    """
    if not habits:
        return {
            "topic": "Define a Habit",
            "reason": "You don't have any learning habits set up yet. Set a daily or weekly topic to kick off your learning loop!",
            "estimated_minutes": 15,
            "category": "programming"
        }

    # Group sessions by topic
    last_session_time = {}
    for s in sessions:
        topic_lower = s.topic.lower().strip()
        session_time = s.timestamp
        if topic_lower not in last_session_time or session_time > last_session_time[topic_lower]:
            last_session_time[topic_lower] = session_time

    today = datetime.datetime.utcnow()
    neglected_habit = None
    max_days_since = -1
    reason = ""

    # Sort habits to ensure deterministic suggestion order if multiple are neglected
    active_habits = [h for h in habits if h.is_active]
    if not active_habits:
        return {
            "topic": "Activate a Habit",
            "reason": "All your learning habits are currently paused. Re-enable a habit to get customized recommendations.",
            "estimated_minutes": 15,
            "category": "programming"
        }

    for habit in active_habits:
        topic_lower = habit.topic.lower().strip()
        if topic_lower not in last_session_time:
            # Never studied! High priority
            days_since = 999
        else:
            days_since = (today - last_session_time[topic_lower]).days

        if days_since > max_days_since:
            max_days_since = days_since
            neglected_habit = habit

    if neglected_habit:
        topic = neglected_habit.topic
        category = neglected_habit.category
        est_min = neglected_habit.estimated_minutes

        if max_days_since == 999:
            reason = f"You haven't logged any sessions for your new habit '{topic}' yet! Let's build momentum with a quick {est_min}-minute session."
        elif max_days_since == 0:
            # Studied today, suggest next habit or positive reinforcement
            # Let's see if there is another habit that has days_since > 0
            other_habits = [h for h in active_habits if h.id != neglected_habit.id]
            other_neglected = None
            other_max = -1
            for h in other_habits:
                h_topic = h.topic.lower().strip()
                h_days = (today - last_session_time[h_topic]).days if h_topic in last_session_time else 999
                if h_days > other_max:
                    other_max = h_days
                    other_neglected = h

            if other_neglected and other_max > 0:
                topic = other_neglected.topic
                category = other_neglected.category
                est_min = other_neglected.estimated_minutes
                reason = f"It's been {other_max} day(s) since you studied '{topic}'. Keep your streak alive with a micro-session!"
            else:
                reason = f"You are all caught up on '{topic}' today! Feel free to review your flashcards or do another session to build your streak."
        else:
            reason = f"It has been {max_days_since} day(s) since you last studied '{topic}'. Revisit this topic to solidify your memory!"
        
        return {
            "topic": topic,
            "reason": reason,
            "estimated_minutes": est_min,
            "category": category
        }
    
    # Fallback default
    return {
        "topic": "General Review",
        "reason": "Log a session on any category to start tracking your learning progress.",
        "estimated_minutes": 20,
        "category": "programming"
    }
