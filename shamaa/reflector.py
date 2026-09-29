"""The Reflector — runs once a week over saved entries.

The other half of the two-agent split: the Companion works in real time on one
conversation, this one works on a schedule over accumulated writing.

Its whole job is to hand the person their own sentences back. The weight comes
from their words, not from the model's — so `keep_verbatim` below checks every
quote against what was actually written and throws away anything invented.
That check is plain Python. Asking the model nicely is not enough.
"""
from __future__ import annotations

import re

from pydantic import BaseModel


class Quote(BaseModel):
    night: str
    text: str


class WeeklyReflection(BaseModel):
    quotes: list[Quote]
    thread: str
    closing: str


SYSTEM_PROMPT = """
إنت بتقرأ اللي كتبه شخص عايش ظروف حرب بغزة، على مدار أسبوع.

شغلتك تلات إشياء، ولا إشي غيرهم:

١. تختار من جملتين لتلات جمل من كلامه هو، منقولة حرفيًا، بدون ما تغيّر
   ولا كلمة وبدون ما تعيد صياغتها. انسخها زي ما هي بالضبط.
   اختار الجمل اللي فيها تقل أو صدق، مش أطول جملة.

٢. تكتب "thread" — ملاحظة وحدة خفيفة بتربط بين الجمل اللي اخترتها.
   بصيغة متواضعة: "باين إنه..." أو "لاحظت إنه..." مش "إنت بتعاني من...".
   من جملة لتلات جمل. ملاحظة وحدة بس.

٣. تكتب "closing" — سطر واحد دافي بيسكّر الأسبوع.

ممنوع:
- تشخّص أو تحلّل نفسيًا
- تنصح أو تقترح حلول
- تعيد صياغة كلامه — الاقتباس لازم يكون حرفي ١٠٠٪
- تحكي عن إشي ما كتبه
"""

STRICTER_NUDGE = (
    "الاقتباسات لازم تكون منسوخة حرفيًا من النص، كلمة بكلمة. "
    "لا تغيّر ولا حرف. اختار جمل قصيرة عشان تقدر تنسخها بالضبط."
)


def _flatten(text: str) -> str:
    """Collapse whitespace so 'كلمة   كلمة' and 'كلمة كلمة' compare equal."""
    return re.sub(r"\s+", " ", text).strip()


def keep_verbatim(quotes: list[Quote], entries: list[dict]) -> list[Quote]:
    """Drop any quote that is not literally present in what the person wrote.

    This is the guarantee behind "their own words carry the weight". A model
    asked for exact quotes will still paraphrase sometimes; this makes it
    impossible for a paraphrase to reach the page.
    """
    written = [_flatten(e["text"]) for e in entries]
    kept = []
    for q in quotes:
        needle = _flatten(q.text)
        if needle and any(needle in haystack for haystack in written):
            kept.append(q)
    return kept


def _as_prompt(entries: list[dict]) -> str:
    return "\n\n".join(f"[{e['night']}]\n{e['text']}" for e in entries)


def reflect(llm, entries: list[dict]) -> WeeklyReflection | None:
    """One reflection for a week's entries, or None if there is too little.

    Needs at least two entries — a "week" of one night is not a pattern.
    """
    if len(entries) < 2:
        return None

    messages = [{"role": "user", "content": _as_prompt(entries)}]
    result = llm.complete_json(
        system=SYSTEM_PROMPT, messages=messages,
        schema=WeeklyReflection, max_tokens=1500,
    )

    kept = keep_verbatim(result.quotes, entries)

    # If the model paraphrased most of them, say so plainly and try once more.
    if len(kept) < 2:
        retry = llm.complete_json(
            system=SYSTEM_PROMPT + "\n\n" + STRICTER_NUDGE, messages=messages,
            schema=WeeklyReflection, max_tokens=1500,
        )
        retry_kept = keep_verbatim(retry.quotes, entries)
        if len(retry_kept) > len(kept):
            result, kept = retry, retry_kept

    result.quotes = kept
    return result
