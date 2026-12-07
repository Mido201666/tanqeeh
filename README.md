# tanqeeh · تنقيح

Lightweight, zero-dependency Python library for normalizing Arabic text.

مكتبة بايثون خفيفة بدون أي اعتماديات لتنظيف وتوحيد النص العربي.

```bash
pip install tanqeeh
```

## Quick start

```python
from tanqeeh import normalize, slugify, is_arabic

normalize("مُحَمَّدٌ  أحمـــد ٢٠٢٦", digits="western")
# 'محمد احمد 2026'

normalize("مُؤسَّسَةٌ", hamza=True, teh_marbuta=True)   # search mode
# 'موسسه'

slugify("مرحباً بالعالم! Hello ٢٠٢٦")
# 'مرحبا-بالعالم-hello-2026'

is_arabic("مرحبا world")
# True
```

## Features · المميزات

| Function | What it does | الوظيفة |
|---|---|---|
| `strip_tashkeel` | Removes harakat, tanween, shadda, Quranic marks | حذف التشكيل |
| `strip_tatweel` | `مـــحمد` → `محمد` | حذف التطويل |
| `normalize_alef` | `أ إ آ ٱ` → `ا` | توحيد الألف |
| `normalize_yaa` | `ى ی` → `ي` | توحيد الياء |
| `normalize_hamza` | `ؤ` → `و`, `ئ` → `ي` (search) | توحيد الهمزات |
| `normalize_teh_marbuta` | `ة` → `ه` (search) | التاء المربوطة |
| `fix_presentation_forms` | Fixes broken glyphs copied from PDFs | إصلاح النص المنسوخ من PDF |
| `normalize_spaces` | Collapses spaces, removes invisible RTL marks | تنظيف المسافات والعلامات المخفية |
| `to_western_digits` / `to_arabic_digits` | `٢٠٢٦` ⇄ `2026` | تحويل الأرقام |
| `normalize` | All of the above in one call | الكل في دالة واحدة |
| `is_arabic` / `arabic_ratio` | Detects Arabic text | كشف النص العربي |
| `slugify` | URL slugs that keep Arabic letters | روابط عربية نظيفة |

Defaults of `normalize()` are safe for display. `hamza` and `teh_marbuta`
are off by default because they lose information; turn them on for search.

## CLI

```bash
tanqeeh "مُحَمَّد ٢٠٢٦" --digits western   # محمد 2026
tanqeeh "مرحباً بالعالم" --slug            # مرحبا-بالعالم
cat article.txt | tanqeeh --search
```

## Contributing · المساهمة

Issues and pull requests are welcome. Run the tests with:

```bash
pip install -e . pytest
pytest
```

## License

MIT © Mohammed Ali
