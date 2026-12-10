#!/usr/bin/env python3
"""Reducer reutilizable para cuatro análisis de AppMetrics con Hadoop Streaming."""
import sys
from decimal import Decimal, InvalidOperation

VALID_JOBS = {
    "response_time_by_device",
    "activity_by_age",
    "purchase_by_profile",
    "event_frequency",
}


def flush(job: str, key, total: Decimal, count: int) -> None:
    if key is None:
        return
    if job == "response_time_by_device":
        average = total / count if count else Decimal("0")
        print(f"{key}\t{average:.2f}\t{count}")
    elif job in {"activity_by_age", "event_frequency"}:
        print(f"{key}\t{count}")
    elif job == "purchase_by_profile":
        average = total / count if count else Decimal("0")
        print(f"{key}\t{total:.2f}\t{count}\t{average:.2f}")


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in VALID_JOBS:
        print(
            "Uso: python3 reducer.py {response_time_by_device|activity_by_age|"
            "purchase_by_profile|event_frequency}",
            file=sys.stderr,
        )
        return 2

    job = sys.argv[1]
    current_key = None
    total = Decimal("0")
    count = 0
    malformed = 0

    for line in sys.stdin:
        line = line.rstrip("\n\r")
        if "\t" not in line:
            malformed += 1
            continue
        key, value = line.split("\t", 1)
        try:
            number = Decimal(value.strip())
        except InvalidOperation:
            malformed += 1
            continue

        if current_key is None:
            current_key = key
        if key != current_key:
            flush(job, current_key, total, count)
            current_key = key
            total = Decimal("0")
            count = 0

        if job in {"activity_by_age", "event_frequency"}:
            count += int(number)
        else:
            total += number
            count += 1

    flush(job, current_key, total, count)
    if malformed:
        print(f"Reducer: {malformed} líneas inválidas omitidas.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
