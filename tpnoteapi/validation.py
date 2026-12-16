"""Vérification des données envoyées par le client."""
from datetime import datetime

from .models import DAYS, DaySchedule

TIME_FORMAT = "%H:%M"


class ValidationError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("Invalid data")
        self.errors = errors


def _required_text(payload: dict, field: str, errors: list[str]) -> str:
    value = payload.get(field)
    if not isinstance(value, str) or not value.strip():
        errors.append(f"'{field}' is required and must be a non-empty string")
        return ""
    return value.strip()


def _parse_time(value, label: str, errors: list[str]):
    try:
        return datetime.strptime(value, TIME_FORMAT).time()
    except (TypeError, ValueError):
        errors.append(f"{label} must be a time in HH:MM format")
        return None


def validate_school(payload: dict) -> str:
    errors: list[str] = []
    name = _required_text(payload, "name", errors)
    if errors:
        raise ValidationError(errors)
    return name


def validate_student(payload: dict) -> tuple[str, str, list[DaySchedule]]:
    errors: list[str] = []
    first_name = _required_text(payload, "first_name", errors)
    last_name = _required_text(payload, "last_name", errors)

    schedule_data = payload.get("schedule")
    schedule: list[DaySchedule] = []
    if not isinstance(schedule_data, list) or len(schedule_data) != 7:
        errors.append("'schedule' must be a list of exactly 7 days")
    else:
        for item in schedule_data:
            if not isinstance(item, dict):
                errors.append("each day of 'schedule' must be an object")
                continue
            day = item.get("day")
            if day not in DAYS:
                errors.append(f"'day' must be one of {', '.join(DAYS)}")
                continue
            arrival = _parse_time(item.get("arrival"), f"{day}.arrival", errors)
            departure = _parse_time(item.get("departure"), f"{day}.departure", errors)
            if arrival and departure and arrival >= departure:
                errors.append(f"{day}: arrival must be before departure")
            schedule.append(DaySchedule(day, arrival, departure))
        days_given = [d.day for d in schedule]
        if len(days_given) == 7 and sorted(days_given) != sorted(DAYS):
            errors.append("'schedule' must contain each day of the week exactly once")

    if errors:
        raise ValidationError(errors)
    return first_name, last_name, schedule


def parse_moment(value: str | None) -> datetime:
    """Heure de la demande, ou l'heure passée dans ?at= (pratique pour tester)."""
    if value is None:
        return datetime.now()
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        raise ValidationError(["'at' must be a date-time like 2026-12-16T09:30"])