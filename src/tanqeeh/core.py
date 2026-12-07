"""Core Arabic text normalization utilities.

All functions are pure, dependency-free and safe to call on mixed
Arabic / Latin text: non-Arabic characters are left untouched.
"""

from __future__ import annotations

import re
import unicodedata

__all__ = [
    "TASHKEEL",
    "TATWEEL",
    "strip_tashkeel",
    "strip_tatweel",
    "normalize_alef",
    "normalize_hamza",
    "normalize_yaa",
    "normalize_teh_marbuta",
    "fix_presentation_forms",
    "normalize_spaces",
    "to_western_digits",
    "to_arabic_digits",
    "normalize",
    "arabic_ratio",
    "is_arabic",
    "slugify",
]

# --- Character tables -------------------------------------------------------

# Harakat, tanween, shadda, sukun, superscript alef and Quranic annotation marks.
TASHKEEL = (
    "\u0610-\u061A"  # Quranic honorifics / small marks
    "\u064B-\u065F"  # fathatan .. wavy hamza below
    "\u0670"  # superscript alef
    "\u06D6-\u06DC"  # Quranic small high ligatures
    "\u06DF-\u06E8"  # Quranic small marks
    "\u06EA-\u06ED"  # Quranic small low marks
)
TATWEEL = "\u0640"

_TASHKEEL_RE = re.compile(f"[{TASHKEEL}]")
_TATWEEL_RE = re.compile(TATWEEL)
_SPACES_RE = re.compile("[ \t\u00A0\u200B-\u200F\u202A-\u202E\u2066-\u2069]+")
_PRESENTATION_RE = re.compile("[\uFB50-\uFDFF\uFE70-\uFEFF]")

_ALEF_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
_HAMZA_MAP = str.maketrans({"ؤ": "و", "ئ": "ي"})
_YAA_MAP = str.maketrans({"ى": "ي", "ی": "ي"})  # incl. Persian yeh
_TEH_MAP = str.maketrans({"ة": "ه"})

_ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
_PERSIAN = "۰۱۲۳۴۵۶۷۸۹"
_WESTERN = "0123456789"
_TO_WESTERN = str.maketrans(_ARABIC_INDIC + _PERSIAN, _WESTERN * 2)
_TO_ARABIC = str.maketrans(_WESTERN + _PERSIAN, _ARABIC_INDIC * 2)

# Arabic letters only (no digits / punctuation), used for ratio detection.
_ARABIC_LETTER_RE = re.compile("[\u0621-\u064A\u0671-\u06D3\u06FA-\u06FF]")


# --- Single-purpose helpers -------------------------------------------------

def strip_tashkeel(text: str) -> str:
    """Remove diacritics (harakat, tanween, shadda, sukun, Quranic marks)."""
    return _TASHKEEL_RE.sub("", text)


def strip_tatweel(text: str) -> str:
    """Remove kashida / tatweel used for visual stretching (مـــحمد -> محمد)."""
    return _TATWEEL_RE.sub("", text)


def normalize_alef(text: str) -> str:
    """Unify alef forms أ إ آ ٱ into bare ا."""
    return text.translate(_ALEF_MAP)


def normalize_hamza(text: str) -> str:
    """Map ؤ -> و and ئ -> ي. Lossy; useful for search only."""
    return text.translate(_HAMZA_MAP)


def normalize_yaa(text: str) -> str:
    """Map alef maqsura ى and Persian yeh ی to ي."""
    return text.translate(_YAA_MAP)


def normalize_teh_marbuta(text: str) -> str:
    """Map ة -> ه. Lossy; useful for search only."""
    return text.translate(_TEH_MAP)


def fix_presentation_forms(text: str) -> str:
    """Convert Arabic presentation forms (common in text copied from PDFs)
    back to standard letters. Only presentation-form characters are touched."""
    return _PRESENTATION_RE.sub(lambda m: unicodedata.normalize("NFKC", m.group()), text)


def normalize_spaces(text: str) -> str:
    """Collapse runs of spaces and remove invisible direction marks."""
    lines = (_SPACES_RE.sub(" ", line).strip() for line in text.split("\n"))
    return "\n".join(lines)


def to_western_digits(text: str) -> str:
    """٠١٢٣ / ۰۱۲۳ -> 0123."""
    return text.translate(_TO_WESTERN)


def to_arabic_digits(text: str) -> str:
    """0123 / ۰۱۲۳ -> ٠١٢٣."""
    return text.translate(_TO_ARABIC)


# --- All-in-one -------------------------------------------------------------

def normalize(
    text: str,
    *,
    presentation_forms: bool = True,
    tashkeel: bool = True,
    tatweel: bool = True,
    alef: bool = True,
    yaa: bool = True,
    hamza: bool = False,
    teh_marbuta: bool = False,
    spaces: bool = True,
    digits: str | None = None,
) -> str:
    """Normalize Arabic text in one call.

    Defaults are safe for display. Enable ``hamza`` and ``teh_marbuta`` for
    search / matching, where losing those distinctions is acceptable.

    ``digits`` may be ``"western"``, ``"arabic"`` or ``None`` (leave as is).
    """
    if not isinstance(text, str):
        raise TypeError(f"text must be str, got {type(text).__name__}")
    if digits not in (None, "western", "arabic"):
        raise ValueError('digits must be None, "western" or "arabic"')

    if presentation_forms:
        text = fix_presentation_forms(text)
    if tashkeel:
        text = strip_tashkeel(text)
    if tatweel:
        text = strip_tatweel(text)
    if alef:
        text = normalize_alef(text)
    if yaa:
        text = normalize_yaa(text)
    if hamza:
        text = normalize_hamza(text)
    if teh_marbuta:
        text = normalize_teh_marbuta(text)
    if digits == "western":
        text = to_western_digits(text)
    elif digits == "arabic":
        text = to_arabic_digits(text)
    if spaces:
        text = normalize_spaces(text)
    return text


# --- Detection --------------------------------------------------------------

def arabic_ratio(text: str) -> float:
    """Share of Arabic letters among all letters (0.0 - 1.0)."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    arabic = sum(1 for c in letters if _ARABIC_LETTER_RE.match(c))
    return arabic / len(letters)


def is_arabic(text: str, threshold: float = 0.5) -> bool:
    """True if at least ``threshold`` of the letters are Arabic."""
    return arabic_ratio(text) >= threshold


# --- Slugs ------------------------------------------------------------------

_SLUG_DROP_RE = re.compile(r"[^\w\s-]", re.UNICODE)
_SLUG_SEP_RE = re.compile(r"[\s_-]+")


def slugify(text: str, separator: str = "-", lowercase: bool = True) -> str:
    """Build a URL slug that keeps Arabic letters.

    >>> slugify("مرحباً بالعالم! Hello 2026")
    'مرحبا-بالعالم-hello-2026'
    """
    text = normalize(text, digits="western")
    text = _SLUG_DROP_RE.sub(" ", text)
    if lowercase:
        text = text.lower()
    text = _SLUG_SEP_RE.sub(separator, text).strip(separator)
    return text
