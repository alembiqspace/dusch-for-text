from dataclasses import dataclass
from core_utils import build_call_path, log_step, validate_bool, validate_non_empty_str

_RUSSIAN_ABC = set("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")
_RUSSIAN_VOCALS = set("аеёиоуыэюя")
_RUSSIAN_CONSONANTS = set("бвгджзйклмнпрстфхцчшщ")
_RUSSIAN_SPECIALS = set("ъь")

_SIMPLE_TABLE = str.maketrans("абвгдзиклмнопрстуф", "abvgdziklmnoprstuf")

_BASE_MAPS: dict[str, dict[str, str]] = {
    "GOST": {
        "е": "e", "ё": "yo", "ж": "zh", "и": "i", "й": "j", "х": "x", "ц": "*",
        "ч": "ch", "ш": "sh", "щ": "shh", "ъ": "``", "ы": "y`", "ь": "`",
        "э": "e`", "ю": "yu", "я": "ya",
    },
    "telegram": {
        "е": "e", "ё": "e", "ж": "j", "и": "i", "й": "i", "х": "h", "ц": "c",
        "ч": "ch", "ш": "sh", "щ": "sc", "ъ": "", "ы": "y", "ь": "",
        "э": "e", "ю": "iu", "я": "ia",
    },
    "ICAO": {
        "е": "e", "ё": "e", "ж": "zh", "и": "i", "й": "i", "х": "kh", "ц": "ts",
        "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "ie", "ы": "y", "ь": "",
        "э": "e", "ю": "iu", "я": "ia",
    },
    "wiki": {
        "е": "*", "ё": "yo", "ж": "zh", "и": "i", "й": "y", "х": "kh", "ц": "ts",
        "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "*", "ы": "y", "ь": "*",
        "э": "e", "ю": "yu", "я": "ya",
    },
    "mosmetro": {
        "е": "e", "ё": "*", "ж": "zh", "и": "*", "й": "y", "х": "kh", "ц": "*",
        "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "*", "ы": "*", "ь": "*",
        "э": "e", "ю": "yu", "я": "ya",
    },
}

SUPPORTED_TRANSLIT_MODES = ("GOST", "ISO", "telegram", "ICAO", "wiki", "mosmetro")


@dataclass(frozen=True)
class TranslitResult:
    text_out: str
    all_variants: dict[str, str]
    call_path: str


def _transliterate_char(
    ch: str,
    prev_ch: str,
    next_ch: str,
    next2_ch: str,
    scheme: str,
) -> str:
    """Транслитерирует один символ по выбранной схеме ('GOST', 'telegram', 'ICAO', 'wiki', 'mosmetro')."""
    ch_low = ch.lower()
    if ch_low not in _RUSSIAN_ABC:
        return ch

    if ch_low in "абвгдзиклмнопрстуф":
        res = ch_low.translate(_SIMPLE_TABLE)
    else:
        res = _BASE_MAPS[scheme][ch_low]

        if res == "*":
            if scheme == "GOST" and ch_low == "ц":
                res = "c" if next_ch in "еийы" else "cz"

            elif scheme == "wiki":
                if ch_low == "е":
                    res = (
                        "ye"
                        if (prev_ch in _RUSSIAN_VOCALS or prev_ch in _RUSSIAN_SPECIALS or prev_ch in ("", " "))
                        else "e"
                    )
                elif ch_low == "ъ":
                    res = "" if (next_ch in "еёюя" or prev_ch in ("", " ")) else "y"
                elif ch_low == "ь":
                    res = (
                        ""
                        if (
                            next_ch in "еёюя"
                            or next_ch in _RUSSIAN_CONSONANTS
                            or prev_ch in ("", " ")
                            or next_ch in ("", " ")
                        )
                        else "y"
                    )

            elif scheme == "mosmetro":
                if ch_low == "ё":
                    res = "yo" if next_ch in _RUSSIAN_SPECIALS else "e"
                elif ch_low == "ц":
                    res = "s" if prev_ch == "т" else "ts"
                elif ch_low in ("ъ", "ь"):
                    res = "y" if next_ch in "аеиоуэ" else ""
                elif ch_low == "ы":
                    res = "" if (next_ch == "й" and next2_ch in ("", " ")) else "y"
                elif ch_low == "и":
                    res = "" if (next_ch == "й" and next2_ch in ("", " ")) else "i"

    return res.upper() if ch.isupper() else res


def _transliterate_by_scheme(text: str, scheme: str) -> str:
    """Прогоняет весь текст по одной нормализованной схеме транслитерации."""
    n = len(text)
    out_chars: list[str] = []
    for i, ch in enumerate(text):
        prev_ch = text[i - 1].lower() if i > 0 else ""
        next_ch = text[i + 1].lower() if i + 1 < n else ""
        next2_ch = text[i + 2].lower() if i + 2 < n else ""
        out_chars.append(_transliterate_char(ch, prev_ch, next_ch, next2_ch, scheme))
    return "".join(out_chars)


def translit_ru(
    text: str,
    mode: str = "GOST",
    *,
    callname: str = "root",
    logger: bool = False,
    include_all_variants: bool = False,
) -> TranslitResult:
    """
    Транслитерирует кириллический текст {text} в латиницу в выбранном режиме {mode}.
    Режимы: 'GOST', 'ISO', 'telegram', 'ICAO', 'wiki', 'mosmetro'.
    """
    call_path = build_call_path(callname, "translit_ru")
    validate_bool(logger, "logger", call_path)
    validate_non_empty_str(text, "text", call_path)

    if not isinstance(mode, str):
        raise TypeError(f'{call_path} >> параметр "mode" должен быть типа str.')
    if mode == "":
        mode = "GOST"
        log_step(logger, call_path, '"mode" задан по умолчанию как "GOST"')

    if mode not in SUPPORTED_TRANSLIT_MODES:
        raise ValueError(
            f'{call_path} >> неизвестный режим "{mode}". Доступны: {", ".join(SUPPORTED_TRANSLIT_MODES)}.'
        )

    log_step(logger, call_path, "валидация пройдена, OK")

    normalized_mode = "GOST" if mode in ("GOST", "ISO") else mode
    text_out = _transliterate_by_scheme(text, normalized_mode)

    all_variants: dict[str, str] = {}
    if include_all_variants:
        for scheme in ("GOST", "telegram", "ICAO", "wiki", "mosmetro"):
            all_variants[scheme] = (
                text_out if scheme == normalized_mode else _transliterate_by_scheme(text, scheme)
            )
    else:
        all_variants[mode] = text_out

    if text == text_out:
        log_step(logger, call_path, "ни один символ не был транслитерирован")
    log_step(logger, call_path, "DONE.")

    return TranslitResult(text_out=text_out, all_variants=all_variants, call_path=call_path)