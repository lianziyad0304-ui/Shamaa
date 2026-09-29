"""Date helpers: which "night" an entry belongs to, and ISO-week bounds."""
from __future__ import annotations

from datetime import date, datetime, timedelta

# Entries written before this hour still belong to the previous night,
# so a 1 a.m. line lands in "tonight" rather than starting a new day.
NIGHT_ROLLOVER_HOUR = 4


def night_key(now: datetime | None = None) -> str:
    now = now or datetime.now()
    shifted = now - timedelta(hours=NIGHT_ROLLOVER_HOUR)
    return shifted.date().isoformat()


def week_bounds(day: date | str | None = None) -> tuple[str, str]:
    """Return (monday, sunday) ISO dates of the ISO week containing `day`."""
    if day is None:
        day = date.fromisoformat(night_key())
    elif isinstance(day, str):
        day = date.fromisoformat(day)
    monday = day - timedelta(days=day.weekday())
    sunday = monday + timedelta(days=6)
    return monday.isoformat(), sunday.isoformat()


ARABIC_DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
ARABIC_MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]


def arabic_date(iso: str) -> str:
    """'2026-09-14' -> 'الاثنين 14 سبتمبر'"""
    d = date.fromisoformat(iso)
    return f"{ARABIC_DAYS[d.weekday()]} {d.day} {ARABIC_MONTHS[d.month - 1]}"


ENGLISH_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday",
                "Friday", "Saturday", "Sunday"]
ENGLISH_MONTHS = ["January", "February", "March", "April", "May", "June",
                  "July", "August", "September", "October", "November", "December"]


def english_date(iso: str) -> str:
    """'2026-09-14' -> 'Monday 14 September'

    Built by hand rather than with strftime, because the no-leading-zero flag
    differs between Windows (%#d) and everywhere else (%-d).
    """
    d = date.fromisoformat(iso)
    return f"{ENGLISH_DAYS[d.weekday()]} {d.day} {ENGLISH_MONTHS[d.month - 1]}"
