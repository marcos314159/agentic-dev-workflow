"""Calcula reposição para um lote sintético recebido pela entrada padrão."""

import json
import re
import sys


MAX_BYTES = 16384


def unique_fields(pairs):
    row = dict(pairs)
    if len(row) != len(pairs):
        raise ValueError("invalid_input")
    return row


def restock(rows):
    if type(rows) is not list or len(rows) > 100:
        raise ValueError("invalid_input")
    seen = set()
    result = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"item", "stock", "minimum"}:
            raise ValueError("invalid_input")
        item = row["item"]
        if not isinstance(item, str) or not re.fullmatch("[A-Z][A-Z0-9]{0,15}", item) or item in seen:
            raise ValueError("invalid_input")
        seen.add(item)
        stock, minimum = row["stock"], row["minimum"]
        if any(type(n) is not int or not 0 <= n <= 10000 for n in (stock, minimum)):
            raise ValueError("invalid_input")
        if stock < minimum:
            result.append({"item": item, "order": minimum - stock})
    return sorted(result, key=lambda line: line["item"])


def main():
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("invalid_input")
        result = restock(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_fields))
    except (ValueError, RecursionError):
        print('{"error":"invalid_input"}')
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
