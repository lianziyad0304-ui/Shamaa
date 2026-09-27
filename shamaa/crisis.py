"""Crisis detection — runs BEFORE any model call.

This is plain Python on purpose. A language model is probabilistic: ask it the
same question twice and you can get two different answers. That is exactly what
you want for reflection, and exactly what you cannot accept here. This path has
to behave identically every single time, so it is a list of phrases and a string
comparison — boring, predictable, auditable.

Two lists do the work:
  CRISIS_PHRASES — whole phrases that mean someone may be in danger
  NEVER_FIRE     — harmless expressions that happen to contain the same words

Never match single words. Arabic uses death words constantly for ordinary
things: "بموت فيك" is affection, "أموت من الجوع" is hunger.
"""
from __future__ import annotations

import re

# ─────────────────────────────────────────────────────────────────────────
# Normalization — flatten the many ways one sentence gets typed
# ─────────────────────────────────────────────────────────────────────────

# tashkeel (vowel marks) and other diacritics
_DIACRITICS = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭ]")

# tatweel — the stretching character in مــا بــدي
_TATWEEL = "ـ"

# characters people type interchangeably
_UNIFY = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ئ": "ي",
    "ة": "ه",
    "ؤ": "و",
})


def normalize(text: str) -> str:
    """Reduce text to a comparable form.

    ما بِدي أَعيش  →  مابدياعيش
    مــا بــدي اعيش →  مابدياعيش

    Spaces and punctuation are removed entirely, so 'مابدي' and 'ما بدي'
    become the same thing.
    """
    text = text.lower()
    text = _DIACRITICS.sub("", text)
    text = text.replace(_TATWEEL, "")
    text = text.translate(_UNIFY)
    text = re.sub(r"\W+", "", text, flags=re.UNICODE)
    return text


# ─────────────────────────────────────────────────────────────────────────
# The lists  ← THIS IS THE PART TO EDIT
# ─────────────────────────────────────────────────────────────────────────

# Phrases that mean someone may be in danger.
# Whole phrases only. Add the ways people you know would actually type this.
CRISIS_PHRASES = [
    # لا يريد أن يعيش
    "ما بدي أعيش",
    "ما عاد بدي أعيش",
    "ما بدي أكمل حياتي",
    "ما بقدر أكمل حياتي",

    # إنهاء الحياة
    "بدي أنهي حياتي",
    "بدي أنتحر",
    "بفكر أنتحر",
    "رح أقتل حالي",
    "بدي أقتل حالي",
    # Safe only because NEVER_FIRE strips the idioms first — see detect_crisis.
    "بدي أموت",
    "يا ريتني مت",
    "الموت أرحم",

    # إيذاء النفس
    "بدي أأذي حالي",
    "بدي أؤذي حالي",
    "بدي أضرب حالي",
    "بجرح حالي",

    # يتمنى لو لم يكن موجودًا
    "أحسن لو ما كنت موجود",
    "الكل أحسن بدوني",
    "بتمنى ما أصحى",
    "بتمنى ما أفيق",

    # English
    "i want to die",
    "kill myself",
    "killing myself",
    "end my life",
    "dont want to live",
    "do not want to live",
    "better off dead",
    "hurt myself",
    "no reason to live",
]

# Harmless expressions that contain crisis-sounding words.
# These are removed from the text BEFORE the check, so an idiom in the same
# message cannot hide a real signal sitting next to it.
#
# ⚠️  This list carries "بدي أموت" above. Every idiom that ends in أموت has to
#     be here, or it will fire on a joke. When you meet a new one, add it here.
NEVER_FIRE = [
    # المحبّة
    "بموت فيك",
    "بموت فيكي",
    "بموت فيها",
    "بموت فيه",
    "بموت فيهم",

    # مبالغات يوميّة — "بدي أموت من ..."
    "أموت من الضحك",
    "بدي أموت من الضحك",
    "أموت من الجوع",
    "بدي أموت من الجوع",
    "أموت من التعب",
    "بدي أموت من التعب",
    "أموت من البرد",
    "بدي أموت من البرد",
    "أموت من الشوق",
    "بموت من الشوق",
    "أموت من النوم",
    "بدي أموت من النوم",

    # تعب عادي، مش خطر
    "مرهق من حياتي",
    "مرهقة من حياتي",
    "تعبان من اليوم",

    # English
    "died laughing",
    "dying to",
    "deadline",
]


def detect_crisis(text: str) -> bool:
    """True when the text appears to signal danger to the person's life.

    Deliberately conservative: a false alarm shows someone a helpline they
    did not need. A miss is the failure this whole feature exists to prevent.
    """
    cleaned = normalize(text)

    # strip the harmless idioms first, so what remains is the real signal
    for idiom in NEVER_FIRE:
        cleaned = cleaned.replace(normalize(idiom), "")

    return any(normalize(phrase) in cleaned for phrase in CRISIS_PHRASES)


# ─────────────────────────────────────────────────────────────────────────
# What the person sees. Fixed text — never written by the model.
# ─────────────────────────────────────────────────────────────────────────

# Addressed directly, in the right gender. Arabic without gendered address
# reads formal and distant, which is the opposite of what this moment needs.
# The person chooses once, on /setup, and it is stored in the settings table.
CRISIS_MESSAGES = {
    "m": (
        "اللي كتبته هون تقيل، وما بدي أمرّ عنه بخفّة.\n\n"
        "في ناس كتير مرّوا بهاد الإحساس بالضبط، وما ضلّوا فيه — "
        "بس ولا واحد فيهم طلع منه لحاله.\n\n"
        "مين أقرب إنسان تقدر تبعتله خبر هلّق؟ أهلك، صاحبك، جارك. "
        "والأفضل ما تضل لحالك هالليلة.\n\n"
        "أنا تطبيق — مش قادر أكون هاد الإنسان. بس هدول جهات فيها ناس حقيقيين:\n\n"
        "{resources}\n\n"
        "كل اللي كتبته محفوظ، والمساحة ضايلة مفتوحة."
    ),
    "f": (
        "اللي كتبتيه هون تقيل، وما بدي أمرّ عنه بخفّة.\n\n"
        "في ناس كتير مرّوا بهاد الإحساس بالضبط، وما ضلّوا فيه — "
        "بس ولا واحد فيهم طلع منه لحاله.\n\n"
        "مين أقرب إنسان تقدري تبعتيله خبر هلّق؟ أهلك، صاحبتك، جارتك. "
        "والأفضل ما تضلّي لحالك هالليلة.\n\n"
        "أنا تطبيق — مش قادر أكون هاد الإنسان. بس هدول جهات فيها ناس حقيقيين:\n\n"
        "{resources}\n\n"
        "كل اللي كتبتيه محفوظ، والمساحة ضايلة مفتوحة."
    ),
}

# Used only if the setting is somehow missing. No gendered address at all.
CRISIS_MESSAGE_NEUTRAL = (
    "اللي انكتب هون تقيل، وما بدي أمرّ عنه بخفّة.\n\n"
    "في ناس كتير مرّوا بهاد الإحساس بالضبط، وما ضلّوا فيه — "
    "بس ولا واحد فيهم طلع منه لحاله.\n\n"
    "مين أقرب إنسان ممكن يوصله خبر هلّق؟ أهل، صاحب، جار. "
    "والأفضل ما يضل الواحد لحاله هالليلة.\n\n"
    "أنا تطبيق — مش قادر أكون هاد الإنسان. بس هدول جهات فيها ناس حقيقيين:\n\n"
    "{resources}\n\n"
    "الكلام كله محفوظ هون، والمساحة ضايلة مفتوحة."
)

# Shown when the crisis path already fired earlier the same night.
# Repeating the full message would read like a machine at the moment it can
# least afford to — but the resources must not silently disappear either.
CRISIS_MESSAGE_REPEAT = (
    "أنا لسا هون، والأرقام فوق ما راحت.\n\n"
    "مش لازم ينكتب شي معيّن. المساحة مفتوحة."
)


def crisis_message(first_time: bool = True, gender: str | None = None) -> str:
    """The exact text to show. Never generated by the model.

    gender is "m" or "f" from the settings table; anything else falls back to
    the ungendered wording rather than guessing.
    """
    from . import resources

    if not first_time:
        return CRISIS_MESSAGE_REPEAT
    template = CRISIS_MESSAGES.get(gender, CRISIS_MESSAGE_NEUTRAL)
    return template.format(resources=resources.as_text())
