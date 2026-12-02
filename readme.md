# Russian & General Text Processing Utilities

A lightweight, zero-dependency Python toolkit for Cyrillic-to-Latin transliteration across multiple official and phonetic standards, substring occurrence tracking, case manipulation, and keyboard layout/numpad symbol conversion.

---

## Project Structure

* **`core_utils.py`** — Shared argument validation (`build_call_path`, `validate_bool`, `validate_non_empty_str`) and structured step-by-step logging (`log_step`). Raises descriptive `TypeError` and `ValueError` exceptions instead of terminating the interpreter.
* **`transliteration.py`** — Context-aware Cyrillic-to-Latin transliteration supporting six schemes (`GOST`, `ISO`, `telegram`, `ICAO`, `wiki`, `mosmetro`) while preserving original character casing.
* **`text_search.py`** — Case-sensitive and case-insensitive substring search for single strings or lists of patterns, returning occurrence counts and a character-level match map.
* **`case_tools.py`** — String case transformations (`lower`, `upper`, `one title`, `titles`, `inverse`) and top-row keyboard symbol-to-digit conversions (`numpad`, `numpad_RU`, `numpad_EN`) with changed-character index tracking.

---

## Requirements

* Python 3.10+
* Standard library only (no external packages required).

---

## Quick Start

```python
from transliteration import translit_ru
from text_search import fragment_search
from case_tools import change_case, convert_numpad_symbols

# 1. Transliterate Cyrillic text
tr_res = translit_ru(
    "Юзер, съешь ещё этих мягких французских булок из Йошкар-Олы!",
    mode="mosmetro",
    callname="example",
    logger=True,
    include_all_variants=True,
)
print("Result:", tr_res.text_out)
print("All schemes:", tr_res.all_variants)

# 2. Search for single or multiple fragments
search_res = fragment_search(
    text="Hello, my little pony world! OH MY LITTLE WORLD",
    fragment=["MY LITTLE", "pony", "WORLDWIDE"],
    case_sensitive=False,
    callname="example",
)
print("Match counts:", search_res.counts)       # [2, 1, 0]
print("Position map:", search_res.positions)

# 3. Change text case
case_res = change_case(
    text="Hello, my LITTLE world!",
    mode="inverse",
    callname="example",
)
print("Inverted case:", case_res.text_out)
print("Changed indices:", case_res.changed_indices)

# 4. Convert top-row keyboard symbols <-> digits
num_res = convert_numpad_symbols(
    text="Code: !№;%:",
    mode="numpad",
    callname="example",
)
print("Digits:", num_res.text_out)  # "Code: 13456"
```

---

## Feature Reference

### 1. Transliteration (`transliteration.py`)
`translit_ru(text, mode="GOST", *, callname="root", logger=False, include_all_variants=False) -> TranslitResult`

| Mode | Standard / Specification | Notes |
| :--- | :--- | :--- |
| `GOST` / `ISO` | GOST 7.79-2000 / ISO 9:1995 | Reversible transliteration (`ц` $\rightarrow$ `c` before `е/и/й/ы`, otherwise `cz`). |
| `telegram` | International Telegram Rules | Ministry of Communications standard (`ъ`/`ь` omitted). |
| `ICAO` | ICAO Doc 9303 | Machine-readable travel document standard. |
| `wiki` | Wikipedia (BGN/PCGN-based) | Context-sensitive phonetic rules for `е`, `ъ`, `ь` based on surrounding vowels/consonants. |
| `mosmetro` | Moscow Metro / Yandex.Maps | Visual/phonetic rules including `-ый`/`-ий` endings and `тц` $\rightarrow$ `ts`. |

### 2. Substring Search (`text_search.py`)
`fragment_search(text, fragment, *, case_sensitive=False, callname="root", logger=False) -> FragmentSearchResult`

* Accepts either a single `str` or a `list[str]` of target substrings.
* Detects overlapping occurrences and returns:
  * `counts`: `list[int]` matching the order of input fragments.
  * `positions`: `list[int | str]` of length `len(text)`, populated with the matched fragment at covered indices and `0` elsewhere.

### 3. Case & Keyboard Conversions (`case_tools.py`)
* `change_case(text, mode="inverse", *, callname="root", logger=False) -> TextTransformResult`
  * Modes: `"lower"`, `"upper"`, `"one title"` (sentence capitalization), `"titles"` (title case per word), `"inverse"` (swap case).
* `convert_numpad_symbols(text, mode="numpad", *, callname="root", logger=False) -> TextTransformResult`
  * `"numpad"`: Converts shifted number-row symbols (`!@#$%^&*()` and `!"№;%:?*()`) back to digits `1234567890`.
  * `"numpad_RU"`: Converts digits `1234567890` to Russian keyboard shifted symbols `!"№;%:?*()`.
  * `"numpad_EN"`: Converts digits `1234567890` to English keyboard shifted symbols `!@#$%^&*()`.