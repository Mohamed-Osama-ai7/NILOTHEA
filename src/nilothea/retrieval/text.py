"""Language-aware analysis for Arabic, English and German."""

import re
import threading
import unicodedata
from functools import lru_cache

import snowballstemmer

from nilothea.evidence.models import Language

_STEMMER = {"ar": "arabic", "en": "english", "de": "german"}
_LOCK = threading.Lock()  # stemmer objects keep state and are not thread-safe
_stemmers = {lang: snowballstemmer.stemmer(name) for lang, name in _STEMMER.items()}
_ARABIC = re.compile(r"[\u0600-\u06ff]")
_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ـ": None})

# Function and question words only. Content words stay, even common ones: BM25 already discounts them.
_RAW_STOP = {
    "en": """a an and are as at be been by can could did do does for from had has have he her him his how i in is it
        its me my of on or our she so that the their them there they this to was we were what when where which who
        whom why will with would you your about into any some one than then just""",
    "de": """aber als am an auf aus bei bin bist da damit dann das dass dem den der des die dies diese dieser dieses
        du ein eine einem einen einer eines er es für gibt hat hatte haben ich im in ist kann man mit nach nicht noch
        oder sich sie sind so über um und uns vom von war waren warum was welche welchem welchen welcher welches wem
        wen wer wie wo wozu wurde wurden zu zum zur wir wird wann mir viel""",
    "ar": """من مين هو هي هم ما ماذا ايه متي امتي اين فين كيف ازاي كم كام لماذا ليه هل في علي الي عن مع اي ان انه انها
        كان كانت كانوا هذا هذه ذلك تلك الذي التي و او ثم قد لا لم لن كل بعد قبل بين هناك يوجد توجد
        به بها له لها عليه""",
}
_STOP = {lang: set(words.split()) for lang, words in _RAW_STOP.items()}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower().translate(_FOLD)
    # Drop Arabic vowel signs; leave German umlauts alone.
    return "".join(c for c in text if not ("\u064b" <= c <= "\u065f" or c == "\u0670"))


def detect_language(text: str) -> Language:
    if _ARABIC.search(text):
        return "ar"
    words = re.findall(r"\w+", normalize(text))
    german = sum(w in _STOP["de"] for w in words) + 2 * bool(re.search("[äöüß]", text.lower()))
    return "de" if german > sum(w in _STOP["en"] for w in words) else "en"


@lru_cache(maxsize=4096)
def terms(text: str, lang: Language) -> tuple[str, ...]:
    words = [w for w in re.findall(r"\w+", normalize(text)) if w not in _STOP[lang]]
    with _LOCK:
        return tuple(_stemmers[lang].stemWords(words))
