def build_call_path(callname: str, func_name: str) -> str:
    """Проверяет callname и формирует полный путь вызова вида 'main > func_name'."""
    if not isinstance(callname, str):
        raise TypeError(f'UNKNOWN > {func_name} >> параметр "callname" должен быть типа str.')
    return f"{callname} > {func_name}"


def validate_bool(value: object, param_name: str, call_path: str) -> None:
    """Проверяет, что параметр имеет булев тип."""
    if not isinstance(value, bool):
        raise TypeError(f'{call_path} >> параметр "{param_name}" должен быть типа bool.')


def validate_non_empty_str(value: object, param_name: str, call_path: str) -> None:
    """Проверяет, что параметр является непустой строкой."""
    if not isinstance(value, str):
        raise TypeError(f'{call_path} >> параметр "{param_name}" должен быть типа str.')
    if value == "":
        raise ValueError(f'{call_path} >> параметр "{param_name}" не может быть пустым.')


def log_step(logger: bool, call_path: str, message: str) -> None:
    """Выводит отладочное сообщение, если включено логирование."""
    if logger:
        print(f"{call_path} >> {message}")