"""Interface text in both languages.

Only the *interface* lives here — the chrome the app owns. What the agents
write (Companion replies, the weekly thread, the crisis message) stays Arabic,
because that is addressed to the person in their own language. Those live in
companion.py, reflector.py and crisis.py.

Adding a language means adding one dict and one option in the toggle.
"""
from __future__ import annotations

STRINGS = {
    "en": {
        "dir": "ltr",
        "other_lang_code": "ar",
        "other_lang_name": "عربي",

        "nav_home": "Home",
        "nav_tonight": "Tonight",
        "nav_week": "This Week",
        "nav_history": "Past Days",

        "index_tagline": "A space to write your night into, quietly, with no one judging you.",
        "index_body": (
            "Shamaa doesn't fix the situation. Nothing fixes what's happening. "
            "But when pressure lasts a long time, a person forgets who they are, "
            "and how they want to treat the people closest to them. "
            "Here you write, and each week we read back what you've been saying."
        ),
        "index_privacy": ("What you write is saved on your own device. To answer you, "
                          "it is also sent to an AI service outside it."),
        "index_cta": "Start tonight →",

        "setup_title": "Before we start",
        "setup_intro": "Just one question, so Shamaa speaks to you the right way. You can change it later.",
        "setup_note": ("Arabic conjugates by gender, and there's no natural neutral "
                       "form in speech — so this is asked once rather than guessed."),
        "setup_female": "Female",
        "setup_male": "Male",
        "setup_submit": "Let's begin",

        "tonight_title": "Tonight",
        "tonight_you": "You",
        "tonight_shamaa": "Shamaa",
        "tonight_pause": "A pause",
        "tonight_empty": "Nothing written yet. Start with any sentence — it doesn't have to be tidy.",
        "tonight_placeholder": "How was your day?",
        "tonight_send": "Send",

        "week_title": "This Week",
        "week_range": "{start} to {end} — {n} night{s} written",
        "week_read": "Read my week",
        "week_again": "Read the week again",
        "week_not_enough": ("Not enough written this week yet. Write two nights or more, "
                            "and we'll read them back together."),
        "week_write": "Write tonight",

        "history_title": "Past Days",
        "history_empty": "No nights saved yet.",
    },

    "ar": {
        "dir": "rtl",
        "other_lang_code": "en",
        "other_lang_name": "English",

        "nav_home": "الرئيسية",
        "nav_tonight": "الليلة",
        "nav_week": "هذا الأسبوع",
        "nav_history": "الأيام السابقة",

        "index_tagline": "مساحة تكتب فيها ليلتك، بهدوء، بدون ما حدا يحكم عليك.",
        "index_body": (
            "شمعة مش برنامج بيصلّح الوضع. ما في إشي بيصلّح اللي صاير. "
            "بس لما يكون الضغط طويل، بينسى الواحد مين هو، وكيف بيحب يعامل أقرب الناس إله. "
            "هون بتكتب، وبنقرأ سوا كل أسبوع شو كنت عم بتحكي."
        ),
        "index_privacy": ("اللي بتكتبه بينحفظ على جهازك. وعشان شمعة ترد عليك، "
                          "بينبعت كمان لخدمة ذكاء اصطناعي برّا الجهاز."),
        "index_cta": "ابدأ الليلة ←",

        "setup_title": "قبل ما نبدأ",
        "setup_intro": "سؤال واحد بس، عشان شمعة تحكي معك بالشكل الصح. بتقدر تغيّره بعدين.",
        "setup_note": "العربي بيفرّق بين المذكّر والمؤنّث، وما في صيغة محايدة طبيعية بالحكي — فمنسأل مرة وحدة بدل ما نخمّن.",
        "setup_female": "أنثى",
        "setup_male": "ذكر",
        "setup_submit": "يلّا نبدأ",

        "tonight_title": "الليلة",
        "tonight_you": "أنت",
        "tonight_shamaa": "شمعة",
        "tonight_pause": "وقفة",
        "tonight_empty": "ما في شي مكتوب لهلّق. ابدأ بأي جملة — ولا لازم تكون مرتّبة.",
        "tonight_placeholder": "كيف كان يومك؟",
        "tonight_send": "أرسل",

        "week_title": "هذا الأسبوع",
        "week_range": "من {start} لـ {end} — {n} ليالي مكتوبة",
        "week_read": "اقرأ أسبوعي",
        "week_again": "اعكس الأسبوع من جديد",
        "week_not_enough": "لسا ما في كفاية كلام لهالأسبوع. اكتب ليلتين أو أكتر، وبنرجع نقرأهم سوا.",
        "week_write": "اكتب الليلة",

        "history_title": "الأيام السابقة",
        "history_empty": "ما في ليالي محفوظة لهلّق.",
    },
}

DEFAULT = "en"


def for_lang(code: str | None) -> dict:
    return STRINGS.get(code or DEFAULT, STRINGS[DEFAULT])
