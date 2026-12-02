from dataclasses import dataclass
from core_utils import build_call_path, log_step, validate_bool, validate_non_empty_str

_NUMPAD_DIGITS = "1234567890"
_NUMPAD_RU = '!"№;%:?*()'
_NUMPAD_EN = "!@#$%^&*()"

_TABLE_TO_DIGITS_EN = str.maketrans(_NUMPAD_EN, _NUMPAD_DIGITS)
_TABLE_TO_DIGITS_RU = str.maketrans(_NUMPAD_RU, _NUMPAD_DIGITS)
_TABLE_TO_RU = str.maketrans(_NUMPAD_DIGITS, _NUMPAD_RU)
_TABLE_TO_EN = str.maketrans(_NUMPAD_DIGITS, _NUMPAD_EN)

SUPPORTED_CASE_MODES = ("lower", "upper", "one title", "titles", "inverse")
SUPPORTED_NUMPAD_MODES = ("numpad", "numpad_RU", "numpad_EN")


@dataclass(frozen=True)
class TextTransformResult:
    text_out: str
    changed_indices: list[int]
    call_path: str


def _collect_diff_indices(original: str, transformed: str, logger: bool, call_path: str) -> list[int]:
    """Возвращает список индексов изменённых символов и логирует изменения."""
    changed: list[int] = []
    for i, (old_ch, new_ch) in enumerate(zip(original, transformed)):
        if old_ch != new_ch:
            changed.append(i)
            log_step(logger, call_path, f'символ "{old_ch}" заменён на "{new_ch}" (position={i})')
    if not changed:
        log_step(logger, call_path, "ни один символ не изменён")
    return changed


def change_case(
    text: str,
    mode: str = "inverse",
    *,
    callname: str = "root",
    logger: bool = False,
) -> TextTransformResult:
    """
    Изменяет регистр символов в {text}.
    Режимы: 'lower', 'upper', 'one title', 'titles', 'inverse'.
    """
    call_path = build_call_path(callname, "change_case")
    validate_bool(logger, "logger", call_path)
    validate_non_empty_str(text, "text", call_path)

    if not isinstance(mode, str):
        raise TypeError(f'{call_path} >> параметр "mode" должен быть типа str.')
    if mode == "":
        mode = "inverse"
        log_step(logger, call_path, '"mode" задан по умолчанию как "inverse"')
    if mode not in SUPPORTED_CASE_MODES:
        raise ValueError(
            f'{call_path} >> неизвестный режим "{mode}". Доступны: {", ".join(SUPPORTED_CASE_MODES)}.'
        )

    if mode == "lower":
        text_out = text.lower()
    elif mode == "upper":
        text_out = text.upper()
    elif mode == "one title":
        text_out = text.capitalize()
    elif mode == "titles":
        text_out = text.title()
    else:  # "inverse"
        text_out = text.swapcase()

    changed = _collect_diff_indices(text, text_out, logger, call_path)
    log_step(logger, call_path, "DONE.")
    return TextTransformResult(text_out=text_out, changed_indices=changed, call_path=call_path)


def convert_numpad_symbols(
    text: str,
    mode: str = "numpad",
    *,
    callname: str = "root",
    logger: bool = False,
) -> TextTransformResult:
    """
    Конвертирует символы верхнего ряда клавиатуры в цифры ('numpad')
    или цифры в символы русской ('numpad_RU') / английской ('numpad_EN') раскладки.
    """
    call_path = build_call_path(callname, "convert_numpad_symbols")
    validate_bool(logger, "logger", call_path)
    validate_non_empty_str(text, "text", call_path)

    if not isinstance(mode, str):
        raise TypeError(f'{call_path} >> параметр "mode" должен быть типа str.')
    if mode not in SUPPORTED_NUMPAD_MODES:
        raise ValueError(
            f'{call_path} >> неизвестный режим "{mode}". Доступны: {", ".join(SUPPORTED_NUMPAD_MODES)}.'
        )

    if mode == "numpad":
        # Исправлена ошибка из оригинала: сначала переводим EN-символы, затем поверх полученной строки — RU-символы
        text_out = text.translate(_TABLE_TO_DIGITS_EN).translate(_TABLE_TO_DIGITS_RU)
    elif mode == "numpad_RU":
        text_out = text.translate(_TABLE_TO_RU)
    else:  # "numpad_EN"
        text_out = text.translate(_TABLE_TO_EN)

    changed = _collect_diff_indices(text, text_out, logger, call_path)
    log_step(logger, call_path, "DONE.")
    return TextTransformResult(text_out=text_out, changed_indices=changed, call_path=call_path)