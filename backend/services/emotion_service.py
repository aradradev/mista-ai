import re
import random


# --- Emotional tone and voice chat ----

def add_emotional_tone(text: str, emotion: str = "neutral") -> str:
    """
    You are an expressive tutor. Keep responses short (one or two short sentences).
    Insert human interjections like "Oh wow", "Haha" or "Yay" when appropriate.
    Use commas and ellipses to create natural pauses.
    Do NOT include editorial notes like "(spoken with...)".
    End lines with short sentences to allow breathing.
    # Make text more human for TTS by inserting plain-word interjections,
    # short pauses (commas/ellipses) and small final exclamations.
    # Avoid emojis and meta-descriptions so the tokeniser doesn't get confused.
    """

    text = re.sub(r"\s+", " ", text.strip())
    text = text.replace("...", "…")

    interjections = {
        "happy": ["Haha", "Yay", "Oh wow", "Great", "Nice"],
        "sad": ["Oh", "Hmm", "I'm sorry", "Ah"],
        "angry": ["Ugh", "Listen", "Hey"],
        "excited": ["Woohoo", "Oh wow", "Amazing", "Yes"],
        "curious": ["Hmm", "Let’s see", "Interesting"],
        "neutral": [""]
    }

    pause_map = {
        "happy": ", ",
        "sad": "… ",
        "angry": " — ",
        "excited": ", ",
        "curious": "… ",
        "neutral": " "
    }

    emotion = emotion if emotion in interjections else "neutral"
    intro = random.choice(interjections[emotion])
    pause = pause_map.get(emotion, " ")

    words = text.split()
    if len(words) > 7 and emotion in ("happy", "excited", "curious"):
        pos = random.randint(2, max(2, len(words)-3))
        words.insert(pos, random.choice(interjections[emotion]))
        text = " ".join(words)

    expressive = f"{intro}{pause}{text}".strip() if intro else text
    expressive = expressive.replace(", ", f",{pause}")
    expressive = expressive.replace("… ", f"…{pause}")

    expressive = expressive.replace(". ", f".{pause}")
    expressive = expressive.replace("? ", f"?{pause}")
    expressive = expressive.replace("! ", f"!{pause}")

    if emotion == "happy" and random.random() > 0.5:
        expressive += " Haha."
    if emotion == "excited" and random.random() > 0.5:
        expressive += " Wow!"
    if emotion == "curious" and random.random() > 0.5:
        expressive += " Hmm."

    expressive = re.sub(r"\s{2,}", " ", expressive).strip()
    return expressive

def detect_emotion_from_text(text: str) -> str:
    """
    Enhanced rule-based emotion detector.
    Analyzes sentiment words, punctuation, and tone indicators.
    """

    text_lower = text.lower()

    # Keyword-based detection
    happy_words = ["great", "awesome", "fun", "haha", "love", "yay", "nice", "cool", "amazing", "joke"]
    sad_words = ["sad", "sorry", "unfortunately", "regret", "pain", "cry", "miss"]
    angry_words = ["angry", "mad", "frustrated", "hate", "annoyed", "furious"]
    excited_words = ["excited", "wow", "incredible", "fantastic", "unbelievable", "amazing", "woohoo"]

    exclamations = text.count("!")
    questions = text.count("?")


    if any(word in text_lower for word in happy_words) or exclamations >=2:
        return "happy"
    elif any(word in text_lower for word in sad_words) or (text_lower.count("...") >=1 and exclamations ==0):
        return "sad"
    elif any(word in text_lower for word in angry_words) or ("!" in text and "?" not in text and exclamations >=1):
        return "angry"
    elif any(word in text_lower for word in excited_words) or (exclamations >=3) or ("!" in text and "?" in text):
        return "excited"
    elif questions >=2 and "?" in text:
        return "curious"
    else:
        return "neutral"

