"""Oráculo independente para o contrato público do piloto."""

import json
from pathlib import Path
import stat
import subprocess
import sys


PILOT = Path(__file__).absolute().parent
EXPECTED = [{"item": "A7", "order": 5}, {"item": "Z9", "order": 2}]


def matches(run, code, expected):
    if run.returncode != code or run.stderr:
        return False
    try:
        def unique(pairs):
            result = dict(pairs)
            if len(result) != len(pairs):
                raise ValueError("duplicate")
            return result
        actual = json.loads(run.stdout, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        return False
    return json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True)


def checked(path, folder=False):
    info = path.lstat()
    expected_type = stat.S_ISDIR if folder else stat.S_ISREG
    if (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not expected_type(info.st_mode) or (not folder and info.st_nlink != 1)):
        raise ValueError("invalid_pilot_file")
    return path


def fixture(name):
    if name not in ("valid.json", "invalid.json"):
        raise ValueError("invalid_pilot_file")
    folder = checked(checked(PILOT, folder=True) / "fixtures", folder=True)
    with checked(folder / name).open("rb") as stream:
        data = stream.read(16385)
    if len(data) > 16384:
        raise ValueError("invalid_pilot_file")
    return data


def invoke(payload):
    program = checked(checked(PILOT, folder=True) / "stock.py")
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", str(program)],
        input=payload, capture_output=True, cwd=PILOT, timeout=5, check=False,
    )


def check():
    valid = fixture("valid.json")
    invalid = fixture("invalid.json")
    return {
        "AC-01": matches(invoke(valid), 0, EXPECTED),
        "AC-02": matches(invoke(invalid), 2, {"error": "invalid_input"}),
        "AC-03": matches(invoke(b"[]"), 0, []) and matches(invoke(valid), 0, EXPECTED),
    }


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--candidate"]:
            raw = sys.stdin.buffer.read(16385)
            candidate = subprocess.CompletedProcess([], 0, raw, b"")
            checks = {"AC-01": len(raw) <= 16384 and matches(candidate, 0, EXPECTED)}
        elif not sys.argv[1:]:
            checks = check()
        else:
            print('{"error":"invalid_arguments"}')
            sys.exit(2)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        checks = dict.fromkeys(("AC-01", "AC-02", "AC-03"), False)
    print(json.dumps(checks))
    sys.exit(0 if all(checks.values()) else 1)
