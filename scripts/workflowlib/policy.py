"""Arquivos autorizados e limites que uma configuração de tarefa não pode ampliar."""

import hashlib
import json
from pathlib import PurePosixPath

from foundation import directory
from .local import BASE, Invalid, regular


# Hashes de referência locais; a comparação não comprova aprovação humana.
POLICIES = {
    "AGENTS.md": "3733d96498ac9a5deec85685c04ff03ea2fe04451fcedabcd6da0174c2871bb4",
    "docs/governanca.md": "cb970c9295bb3da762a1e41f7925268ac09da057e43c7be25af5ec344b61ca21",
}
CORE = frozenset(("policy", "pilot", "unit"))
FIXTURES = frozenset(("semgrep", "sonarqube", "eslint", "junit"))


def asset(base, name, allowed, limit=131072):
    if not isinstance(name, str) or name not in allowed:
        raise Invalid("file_not_allowed")
    parts = PurePosixPath(name).parts  # 'allowed' contém somente caminhos constantes do código.
    parent = directory(base)
    for part in parts[:-1]:
        parent = directory(parent / part)
    path = parent / parts[-1]
    if regular(path).st_size > limit:
        raise Invalid("file_too_large")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise Invalid("file_too_large")
    return data


def digest(data):
    return hashlib.sha256(data).hexdigest()


def policies(base=BASE):
    for name, expected in POLICIES.items():
        data = asset(base, name, POLICIES)
        if digest(data.replace(b"\r\n", b"\n")) != expected:
            raise Invalid("policy_changed")
    return {"verified": list(POLICIES)}


def json_data(data):
    def fields(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise Invalid("duplicate_field")
        return obj

    def invalid_number(_):
        raise Invalid("invalid_json")

    try:
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=fields, parse_constant=invalid_number)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise Invalid("invalid_json") from None


def profile(data):
    obj = json_data(data)
    if type(obj) is not dict or set(obj) != {"schema", "required", "optional"}:
        raise Invalid("invalid_profile")
    if type(obj["schema"]) is not int or obj["schema"] != 1:
        raise Invalid("invalid_profile")
    for field in ("required", "optional"):
        items = obj[field]
        if (type(items) is not list or any(type(k) is not str or k not in CORE | FIXTURES for k in items)
                or len(items) != len(set(items))):
            raise Invalid("invalid_profile")
    required, optional = set(obj["required"]), set(obj["optional"])
    if not CORE <= required or required & optional:
        raise Invalid("required_check_missing_or_duplicated")
    return obj
