#!/usr/bin/env python3
"""Mapper reutilizable para cuatro análisis de AppMetrics con Hadoop Streaming."""
import sys
from decimal import Decimal, InvalidOperation

VALID_JOBS = {
    "response_time_by_device",
    "activity_by_age",
    "purchase_by_profile",
    "event_frequency",
}

def parse_record(line: str) -> dict:
    """Parsea campos separados por |, en formato campo=valor (o campo:valor)."""
    record = {}
    for item in line.strip().split("|"):
        item = item.strip()
        if not item:
            continue
        if "=" in item:
            key, value = item.split("=", 1)
        elif ":" in item:
            key, value = item.split(":", 1)
        else:
            continue
        record[key.strip().lower()] = value.strip()
    return record

def age_range(age_value: str) -> str:
    age = int(age_value)
    if age < 18:
        return "<18"
    if age <= 24:
        return "18-24"
    if age <= 34:
        return "25-34"
    if age <= 44:
        return "35-44"
    if age <= 54:
        return "45-54"
    return "55+"

def emit(key: str, value: str) -> None:
    if any(char in key or char in value for char in ("\t", "\n", "\r")):
        return
    print(f"{key}\t{value}")

def map_record(job: str, record: dict) -> None:
    if job == "response_time_by_device":
        device = record.get("device")
        response_time = record.get("response_time_ms")
        if not device or response_time is None:
            return
        value = Decimal(response_time)
        if value >= 0:
            emit(device, str(value))

    elif job == "activity_by_age":
        age = record.get("age")
        if age is not None:
            emit(age_range(age), "1")

    elif job == "purchase_by_profile":
        if record.get("event", "").strip().lower() != "purchase":
            return
        age = record.get("age")
        country = record.get("country")
        device = record.get("device")
        amount_text = record.get("purchase_amount_usd")
        if not all((age, country, device, amount_text)):
            return
        amount = Decimal(amount_text)
        if amount > 0:
            emit(f"{age_range(age)}|{country}|{device}", str(amount))

    elif job == "event_frequency":
        event = record.get("event")
        if event:
            emit(event.strip().lower(), "1")

def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in VALID_JOBS:
        print(
            "Uso: python3 mapper.py {response_time_by_device|activity_by_age|"
            "purchase_by_profile|event_frequency}",
            file=sys.stderr,
        )
        return 2

    job = sys.argv[1]
    malformed = 0
    for line in sys.stdin:
        try:
            record = parse_record(line)
            if not record:
                malformed += 1
                continue
            map_record(job, record)
        except (ValueError, InvalidOperation, KeyError):
            malformed += 1

    if malformed:
        print(f"Mapper: {malformed} líneas inválidas o incompletas omitidas.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
