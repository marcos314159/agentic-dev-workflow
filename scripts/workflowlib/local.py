"""Limites de entrada e armazenamento operacional dentro da worktree."""

import re
import stat

from foundation import BASE, directory, metadata


class Invalid(ValueError):
    """Código público constante, definido pela aplicação."""


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,39}", value):
        raise Invalid("invalid_id")
    return value


def bounded_int(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise Invalid("invalid_number")
    return value


def label(value):
    if not isinstance(value, str) or len(value) > 400 or not value.strip() or not value.isprintable():
        raise Invalid("invalid_text")
    return value


def space_dir(space, create=False, base=BASE):
    if (not isinstance(space, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", space)
            or re.fullmatch(r"con|prn|aux|nul|com[0-9]|lpt[0-9]", space)):
        raise Invalid("invalid_space")
    path = directory(base)
    for part in (".foundation-local", space):
        path = path / part
        if create:
            path.mkdir(exist_ok=True)
        directory(path)
    return path


def regular(path, missing_ok=False):
    try:
        info = metadata(path)
    except FileNotFoundError:
        if missing_ok:
            return None
        raise
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise Invalid("unsafe_file")
    return info
