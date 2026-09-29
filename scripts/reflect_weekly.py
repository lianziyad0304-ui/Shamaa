"""Generate this week's reflection from the command line.

    .venv/Scripts/python.exe scripts/reflect_weekly.py

This is what makes the Reflector a genuinely scheduled agent rather than a
button on a page: point Windows Task Scheduler (or cron) at it once a week and
the reflection is waiting when the person opens "هذا الأسبوع".

Same code path as the button — reflector.reflect() — so there is one
implementation, not two that can drift apart.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from shamaa import db, nights, reflector      # noqa: E402
from shamaa import llm as llm_module          # noqa: E402

DB_PATH = Path(__file__).resolve().parent.parent / "shamaa.db"


def main() -> int:
    llm = llm_module.build_llm()
    if llm is None:
        print("No OPENROUTER_API_KEY in .env — cannot reflect.")
        return 1

    start, end = nights.week_bounds()
    entries = db.user_entries_between(DB_PATH, start, end)
    print(f"week {start} → {end}: {len(entries)} entries")

    if len(entries) < 2:
        print("Not enough written this week. Nothing to reflect on.")
        return 0

    try:
        result = reflector.reflect(llm, entries)
    except Exception as exc:
        print(f"Reflector failed: {exc}")
        return 1

    if result is None or not result.quotes:
        print("No quotes survived the verbatim check. Nothing saved.")
        return 1

    db.save_reflection(
        DB_PATH, start,
        [q.model_dump() for q in result.quotes],
        result.thread, result.closing,
    )
    print(f"\nSaved {len(result.quotes)} quotes for week starting {start}:\n")
    for q in result.quotes:
        print(f"  [{q.night}] {q.text}")
    print(f"\n  {result.thread}")
    print(f"  {result.closing}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
