# emotion_engine.py

"""
Simple keyword-based emotion detection engine.

Used to:
- Tag each user message with an emotion label
- Decide which small tip to show in the UI
"""


EMOTION_KEYWORDS = {
    "anxious": [
        "anxious", "anxiety", "panic", "panicking",
        "nervous", "scared", "fear", "afraid", "worried", "worry"
    ],
    "sad": [
        "sad", "depressed", "depression", "cry", "crying",
        "upset", "lonely", "alone", "broken", "empty", "worthless"
    ],
    "stressed": [
        "stress", "stressed", "pressure", "overload", "overwhelmed",
        "exam", "exams", "test", "tests", "assignment", "deadlines"
    ],
    "angry": [
        "angry", "anger", "frustrated", "frustrating",
        "irritated", "annoyed", "mad"
    ],
    "tired": [
        "tired", "exhausted", "burnout", "burned out",
        "drained", "sleepy", "fatigued"
    ],
    "positive": [
        "happy", "excited", "grateful", "confident",
        "motivated", "good", "great", "proud"
    ],
}


def detect_emotion(message: str) -> str:
    """
    Very simple keyword-based emotion detection.

    Returns one of:
        "anxious", "sad", "stressed", "angry", "tired", "positive", "unknown"
    """
    text = message.lower()

    for emotion, keywords in EMOTION_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                return emotion

    return "unknown"
