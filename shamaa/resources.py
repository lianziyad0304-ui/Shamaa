"""Crisis resources shown inside the hard-coded crisis message.

WHAT "CHECKED_ON" MEANS HERE — read this before trusting it.

It means: on that date, this number was published by the organisation itself
(its own website), and the number is a short national code rather than a
toll-free or private prefix.

It does NOT mean anyone dialled it. Nobody has. In Gaza, phone networks drop
for days at a time, organisations are displaced, and a number that is correct
on paper can still ring out. If this app is ever put in front of real people,
somebody with local knowledge has to confirm these first.

WHY ONLY TWO NUMBERS

Three other candidates were found and deliberately left out:

  - برنامج غزة للصحة النفسية, 1800 222 333 — Gaza-specific and a good fit, but
    toll-free 1800 prefixes depend on infrastructure that tends to fail first.
  - GCMHP Gaza City centre, 059 238 7171 — a direct mobile line, which can
    move with the person holding the phone.
  - سوا, 164 — a real alternate for 121, but listing two numbers for one
    organisation adds reading for no extra reach.

What survives is what is most likely to still work: two short national codes
that have been in use for decades and that most people already know by heart.
"""
from __future__ import annotations

CHECKED_ON: str | None = "2026-09-27"

RESOURCES: list[dict[str, str]] = [
    {
        "name": "الهلال الأحمر الفلسطيني",
        "contact": "101",
        "note": "طوارئ وإسعاف",
        "source": "https://www.palestinercs.org/en/Article/11233/101-Call-Center",
    },
    {
        "name": "مؤسسة سوا",
        "contact": "121",
        "note": "دعم نفسي، مجاني، 24 ساعة، بيشتغل بغزة والضفة",
        "source": "https://sawa.ps",
    },
]

# Always shown, under the numbers. A number can go dead; this sentence cannot.
ALWAYS_TRUE = (
    "— وإذا ما حدا رد، الأفضل الوصول لأقرب حدا محلّ ثقة، "
    "أو لأقرب طاقم طبي أو نقطة إسعاف قريبة."
)


def is_checked() -> bool:
    return bool(CHECKED_ON) and bool(RESOURCES)


def as_text() -> str:
    """The resource block as it appears in the crisis message."""
    lines = []
    if is_checked():
        for r in RESOURCES:
            line = f"— {r['name']}: {r['contact']}"
            if r.get("note"):
                line += f" — {r['note']}"
            lines.append(line)
    lines.append(ALWAYS_TRUE)
    return "\n".join(lines)
