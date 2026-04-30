import json
import re
from pathlib import Path
from rapidfuzz import process, fuzz
import nltk
from nltk.stem import WordNetLemmatizer
import spacy

# ==============================
# Setup
# ==============================
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4", quiet=True)

nlp = spacy.load("en_core_web_sm")

BASE_DIR = Path(__file__).resolve().parent
VIDEO_DIR = BASE_DIR / "data/videos/pk-hfad-1.videos-mp4"
JSON_PATH = BASE_DIR / "data/parallel_texts/pk-dictionary-mapping.json"

LANG = "en"

SIMILARITY_THRESHOLD = 80
PLAYBACK_SPEED = 1.3
FINGERSPELL_SPEED = 3.5

WORDLESS_VIDEO = VIDEO_DIR / "pk-hfad-1_wordless.mp4"

lemmatizer = WordNetLemmatizer()

# ==============================
# Stopwords & Grammar Helpers
# ==============================
STOPWORDS = {
    "is","am","are","was","were","be","been",
    "a","an","the","in","on","at","to","for",
    "from","of","because","and","or","but",
    "this","that","these","those","will","shall"
}

AUX_VERBS = {"is","am","are","was","were","be","been","being","do","does","did"}

CONTRACTIONS = {
    "it's":"it","i'm":"i","you're":"you",
    "he's":"he","she's":"she","they're":"they",
    "we're":"we","can't":"can","don't":"do","doesn't":"does"
}

# ==============================
# Utility
# ==============================
def normalize(text):
    text = text.lower()
    text = re.sub(r"pk-hfad-1_", "", text)
    text = re.sub(r"\.mp4$", "", text)
    text = text.split("(")[0]
    text = re.sub(r"[^\w]", "", text)
    return text

# ==============================
# Load Mapping
# ==============================
with open(JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

mapping = data[0]["mapping"]
token_to_label = {}

for item in mapping:
    label = item["label"]
    tokens = item.get("token", {}).get(LANG, [])
    for t in tokens:
        token_to_label[t.lower()] = label

# ==============================
# Phrase Dictionary
# ==============================
phrase_dict = {}
for item in mapping:
    label = item["label"]
    tokens = item.get("token", {}).get(LANG, [])
    for phrase in tokens:
        if " " in phrase:
            phrase_dict[phrase.lower()] = label

# ==============================
# Video Search
# ==============================
def find_video_by_word(word):
    word_norm = normalize(word)
    for video in VIDEO_DIR.glob("*.mp4"):
        if word_norm == normalize(video.name):
            return video
    return None

def find_video_by_label(label):
    label_norm = normalize(label)
    for video in VIDEO_DIR.glob("*.mp4"):
        if label_norm == normalize(video.name):
            return video
    return None

# ==============================
# Label Search
# ==============================
def search_label(word):
    if word in token_to_label:
        return token_to_label[word]
    match = process.extractOne(word, token_to_label.keys(), scorer=fuzz.ratio)
    if match and match[1] >= SIMILARITY_THRESHOLD:
        return token_to_label[match[0]]
    return None

# ==============================
# 🔥 ADVANCED PSL GRAMMAR
# ==============================
def convert_to_psl_order(text):
    doc = nlp(text)

    subject = []
    object_ = []
    verb = []
    time = []
    question = []
    negation = []
    others = []

    # Detect question
    is_question = any(token.tag_ in ["WDT", "WP", "WRB"] for token in doc)

    for token in doc:
        word = token.text.lower()

        # Skip unnecessary words
        if word in STOPWORDS or word in AUX_VERBS:
            continue

        # Question words
        if token.tag_ in ["WDT", "WP", "WRB"]:
            question.append(word)
            continue

        # Negation
        if token.dep_ == "neg" or word in ["not", "no", "never"]:
            negation.append("not")
            continue

        # Time expressions
        if token.ent_type_ in ["DATE", "TIME"]:
            time.append(word)
            continue

        # Subject
        if token.dep_ in ["nsubj", "nsubjpass"]:
            subject.append(word)

        # Object
        elif token.dep_ in ["dobj", "pobj", "attr"]:
            object_.append(word)

        # Verb (base form)
        elif token.pos_ == "VERB":
            verb.append(token.lemma_)

        else:
            others.append(word)

    # ==============================
    # PSL STRUCTURE RULES
    # ==============================

    # Question: YOU WHAT / YOU HOW
    if is_question:
        return " ".join(subject + object_ + question)

    # Negation: I GO NOT
    if negation:
        return " ".join(time + subject + object_ + verb + negation)

    # Default PSL
    return " ".join(time + subject + object_ + verb + others)

# ==============================
# Preprocess Word
# ==============================
def preprocess_word(word):
    word = word.lower()

    if word in CONTRACTIONS:
        word = CONTRACTIONS[word]

    if word in STOPWORDS or word in AUX_VERBS:
        return None

    lemma = lemmatizer.lemmatize(word, pos="v")
    lemma = lemmatizer.lemmatize(lemma, pos="n")

    return lemma

# ==============================
# Fingerspelling
# ==============================
def spell_word(word, video_sequence):
    for letter in word:
        if letter.isalpha():
            video = find_video_by_word(letter)
            if video:
                video_sequence.append((video, FINGERSPELL_SPEED))

# ==============================
# Phrase Detection
# ==============================
def detect_phrase(text):
    text = text.lower()
    for phrase in phrase_dict:
        if phrase in text:
            return phrase, phrase_dict[phrase]
    return None, None

# ==============================
# PSL Conversion Pipeline
# ==============================
def psl_from_transcription(input_data, return_sequence=False):
    segments = input_data if isinstance(input_data, list) else json.load(open(input_data, "r", encoding="utf-8"))

    video_sequence = []

    for seg in segments:
        text = seg.get("text","")

        # Phrase-level detection
        phrase, label = detect_phrase(text)
        if phrase:
            video = find_video_by_label(label)
            if video:
                video_sequence.append((video, PLAYBACK_SPEED))
                continue

        # 🔥 Apply PSL grammar
        text = convert_to_psl_order(text)

        doc = nlp(text)

        for token in doc:
            raw_word = token.text.lower()

            if not raw_word.isalpha():
                continue

            word = preprocess_word(raw_word)

            if word is None:
                continue

            # Direct match
            video = find_video_by_word(word)
            if video:
                video_sequence.append((video, PLAYBACK_SPEED))
                continue

            # Label match
            label = search_label(word)
            if label:
                video = find_video_by_label(label)
                if video:
                    video_sequence.append((video, PLAYBACK_SPEED))
                    continue

            # Fingerspelling
            if len(word) <= 4:
                spell_word(word, video_sequence)
                continue

            # Fallback
            video_sequence.append((WORDLESS_VIDEO, PLAYBACK_SPEED))

    return video_sequence if return_sequence else video_sequence