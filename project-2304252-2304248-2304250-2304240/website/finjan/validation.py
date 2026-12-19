import re
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo

from .db import Invalid

CAIRO = ZoneInfo("Africa/Cairo")


def text(data, key, length, required=True):
    value = data.get(key, "")
    if not isinstance(value, str):
        raise Invalid()
    value = value.strip()
    if len(value) > length or (required and not value):
        raise Invalid()
    return value or None


def integer(data, key, minimum=1, maximum=2**63 - 1):
    value = text(data, key, 20)
    if not re.fullmatch(r"[0-9]+", value):
        raise Invalid()
    result = int(value)
    if not minimum <= result <= maximum:
        raise Invalid()
    return result


def decimal(data, key, minimum=0, maximum=99999999, places=2):
    value = text(data, key, 20)
    try:
        number = Decimal(value)
        if (
            not number.is_finite()
            or not Decimal(str(minimum)) <= number <= Decimal(str(maximum))
            or number != number.quantize(Decimal(1).scaleb(-places))
        ):
            raise Invalid()
        return number
    except InvalidOperation:
        raise Invalid() from None


def choice(data, key, options):
    value = text(data, key, 100)
    if value not in options:
        raise Invalid()
    return value


def email(data):
    value = text(data, "email", 254).lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
        raise Invalid()
    return value


def password(data, key="password"):
    value = data.get(key, "")
    if not isinstance(value, str) or not 12 <= len(value) <= 128:
        raise Invalid("Password must have 12–128 characters")
    return value


def cairo_datetime(value):
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is not None or "T" not in value:
            raise ValueError()
        return parsed.replace(tzinfo=CAIRO).astimezone(UTC).replace(tzinfo=None)
    except (ValueError, TypeError, OverflowError):
        raise Invalid() from None


def date_range(data):
    try:
        start = date.fromisoformat(data.get("start") or "2020-01-01")
        end = date.fromisoformat(
            data.get("end") or datetime.now(CAIRO).date().isoformat()
        )
        if start > end or end.year >= 9999:
            raise ValueError()
        return tuple(
            datetime.combine(day, time.min, CAIRO).astimezone(UTC).replace(tzinfo=None)
            for day in (start, end + timedelta(days=1))
        )
    except (ValueError, TypeError, OverflowError):
        raise Invalid() from None
