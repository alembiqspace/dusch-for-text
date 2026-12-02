from dataclasses import dataclass
from core_utils import build_call_path, log_step, validate_bool, validate_non_empty_str


@dataclass(frozen=True)
class FragmentSearchResult:
    positions: list[int | str]  # Список длины len(text): 0 или найденный фрагмент в позиции старта
    counts: list[int]           # Количество вхождений каждого фрагмента из входного списка
    call_path: str


def _normalize_inputs(
    text: str,
    fragment: str | list[str],
    case_sensitive: bool,
    call_path: str,
) -> tuple[str, list[str]]:
    """Приводит фрагмент(ы) к списку и применяет регистр согласно case_sensitive."""
    if isinstance(fragment, str):
        fragments = [fragment]
    elif isinstance(fragment, list) and all(isinstance(item, str) for item in fragment):
        fragments = list(fragment)
    else:
        raise TypeError(f'{call_path} >> параметр "fragment" должен быть str или list[str].')

    if any(item == "" for item in fragments):
        raise ValueError(f'{call_path} >> искомый фрагмент не может быть пустой строкой.')

    if case_sensitive:
        return text, fragments
    return text.lower(), [f.lower() for f in fragments]


def _find_all_starts(haystack: str, needle: str) -> list[int]:
    """Находит стартовые индексы всех вхождений (включая перекрывающиеся) подстроки needle в haystack."""
    starts: list[int] = []
    pos = haystack.find(needle, 0)
    while pos != -1:
        starts.append(pos)
        pos = haystack.find(needle, pos + 1)
    return starts


def fragment_search(
    text: str,
    fragment: str | list[str],
    *,
    case_sensitive: bool = False,
    callname: str = "root",
    logger: bool = False,
) -> FragmentSearchResult:
    """Ищет вхождения {fragment} (строки или списка строк) в {text}."""
    call_path = build_call_path(callname, "fragment_search")
    validate_bool(logger, "logger", call_path)
    validate_bool(case_sensitive, "case_sensitive", call_path)
    validate_non_empty_str(text, "text", call_path)

    text_norm, fragments_norm = _normalize_inputs(text, fragment, case_sensitive, call_path)
    log_step(logger, call_path, "валидация и нормализация пройдены, OK")

    positions: list[int | str] = [0] * len(text)
    counts: list[int] = []

    for frag in fragments_norm:
        starts = _find_all_starts(text_norm, frag)
        counts.append(len(starts))
        frag_len = len(frag)
        for start in starts:
            for offset in range(frag_len):
                idx = start + offset
                if positions[idx] == 0:
                    positions[idx] = frag

    if counts:
        if max(counts) == 0:
            log_step(logger, call_path, f"фрагменты из {fragment!r} не найдены, OK")
        elif min(counts) > 0:
            log_step(logger, call_path, f"найден каждый фрагмент из {fragment!r}, OK")
        else:
            log_step(logger, call_path, f"найден хотя бы один фрагмент из {fragment!r}, OK")

    log_step(logger, call_path, "DONE.")
    return FragmentSearchResult(positions=positions, counts=counts, call_path=call_path)