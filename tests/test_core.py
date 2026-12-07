import pytest

from tanqeeh import (
    arabic_ratio,
    fix_presentation_forms,
    is_arabic,
    normalize,
    normalize_alef,
    normalize_spaces,
    slugify,
    strip_tashkeel,
    strip_tatweel,
    to_arabic_digits,
    to_western_digits,
)
from tanqeeh.cli import main


def test_strip_tashkeel():
    assert strip_tashkeel("مُحَمَّدٌ") == "محمد"
    assert strip_tashkeel("الرَّحْمٰنِ") == "الرحمن"


def test_strip_tatweel():
    assert strip_tatweel("مـــحـمد") == "محمد"


def test_normalize_alef():
    assert normalize_alef("أحمد إبراهيم آمنة ٱلله") == "احمد ابراهيم امنة الله"


def test_digits():
    assert to_western_digits("٢٠٢٦ و ۱۴") == "2026 و 14"
    assert to_arabic_digits("2026") == "٢٠٢٦"


def test_presentation_forms():
    # "سلام" written with presentation-form glyphs (as copied from some PDFs)
    assert fix_presentation_forms("\uFEB3\uFEDF\uFE8E\uFEE1") == "سلام"
    assert fix_presentation_forms("abc") == "abc"


def test_normalize_spaces_removes_bidi_marks():
    assert normalize_spaces("  مرحبا\u200f   بك  ") == "مرحبا بك"
    assert normalize_spaces("سطر  أول\nسطر   ثاني") == "سطر أول\nسطر ثاني"


def test_normalize_defaults_keep_teh_and_hamza():
    assert normalize("مُؤسَّسَةٌ") == "مؤسسة"


def test_normalize_search_mode():
    assert normalize("مُؤسَّسَةٌ", hamza=True, teh_marbuta=True) == "موسسه"


def test_normalize_yaa():
    assert normalize("مصطفى") == "مصطفي"


def test_normalize_mixed_text_untouched_latin():
    assert normalize("Hello  مُحَمَّد 123") == "Hello محمد 123"


def test_normalize_bad_args():
    with pytest.raises(ValueError):
        normalize("x", digits="roman")
    with pytest.raises(TypeError):
        normalize(123)


def test_detection():
    assert is_arabic("مرحبا بالعالم")
    assert not is_arabic("hello world")
    assert arabic_ratio("") == 0.0
    assert 0.4 < arabic_ratio("abc ابت") < 0.6


def test_slugify():
    assert slugify("مرحباً بالعالم! Hello ٢٠٢٦") == "مرحبا-بالعالم-hello-2026"
    assert slugify("  --أهلاً__وسهلاً--  ") == "اهلا-وسهلا"
    assert slugify("a b", separator="_") == "a_b"


def test_cli(capsys):
    assert main(["مُحَمَّد ٢٠٢٦", "--digits", "western"]) == 0
    assert capsys.readouterr().out.strip() == "محمد 2026"
    main(["مرحباً بالعالم", "--slug"])
    assert capsys.readouterr().out.strip() == "مرحبا-بالعالم"
