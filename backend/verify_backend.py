import datetime
from ai_utils import run_sm2, generate_flashcards_from_notes, suggest_next_session

class MockObject:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

def test_sm2():
    print("Testing SM-2 Spaced Repetition Algorithm...")
    # Initial review, perfect response (5)
    r1 = run_sm2(5, 2.5, 1, 0)
    assert r1["repetitions"] == 1
    assert r1["interval"] == 1
    assert r1["easiness"] > 2.5
    print("  Repetition 1 success:", r1)

    # Next review, correct with hesitation (4)
    r2 = run_sm2(4, r1["easiness"], r1["interval"], r1["repetitions"])
    assert r2["repetitions"] == 2
    assert r2["interval"] == 6
    print("  Repetition 2 success:", r2)

    # Blackout response (0) should reset repetitions and interval
    r3 = run_sm2(0, r2["easiness"], r2["interval"], r2["repetitions"])
    assert r3["repetitions"] == 0
    assert r3["interval"] == 1
    assert r3["easiness"] < r2["easiness"]
    print("  Blackout reset success:", r3)
    print("SM-2 tests passed!\n")

def test_flashcard_generation():
    print("Testing Note Summarizer / Flashcard Generator...")
    notes = """
    Q: What is a closure in JS?
    A: A function bundled together with references to its surrounding state.

    Figma: A web-based vector graphics editor.
    Figma components - reusable UI elements.
    
    This is an arbitrary line with no formatting.
    """
    cards = generate_flashcards_from_notes("JavaScript / Figma", notes)
    assert len(cards) == 3
    # Check first card (Q: A:)
    assert "closure in JS" in cards[0]["front"]
    assert "bundled together" in cards[0]["back"]
    # Check second card (Concept: Definition)
    assert "definition of 'Figma'" in cards[1]["front"]
    assert "vector graphics editor" in cards[1]["back"]
    # Check third card (Term - Definition)
    assert "Figma components" in cards[2]["front"]
    assert "reusable UI elements" in cards[2]["back"]
    
    print("  Generated cards:")
    for c in cards:
        print(f"    Front: {c['front']}\n    Back: {c['back']}\n")
    print("Flashcard generation tests passed!\n")

def test_suggestions():
    print("Testing Smart Recommendations...")
    # Setup some mock habits and sessions
    habits = [
        MockObject(id=1, topic="React Hooks", category="programming", estimated_minutes=15, is_active=True),
        MockObject(id=2, topic="Spanish Vocabulary", category="language", estimated_minutes=10, is_active=True),
        MockObject(id=3, topic="Color Theory", category="design", estimated_minutes=20, is_active=False) # Inactive
    ]
    
    # Session list empty: should suggest first active habit
    s1 = suggest_next_session(habits, [])
    assert s1["topic"] == "React Hooks"
    print("  No sessions suggestions success:", s1)

    # Log session for React Hooks just now
    sessions = [
        MockObject(topic="React Hooks", timestamp=datetime.datetime.utcnow())
    ]
    # Now it should suggest Spanish Vocabulary because React Hooks was studied today and Spanish wasn't
    s2 = suggest_next_session(habits, sessions)
    assert s2["topic"] == "Spanish Vocabulary"
    print("  Neglected topic suggestion success:", s2)
    print("Suggestions tests passed!\n")

if __name__ == "__main__":
    test_sm2()
    test_flashcard_generation()
    test_suggestions()
    print("All backend core unit tests passed successfully!")
