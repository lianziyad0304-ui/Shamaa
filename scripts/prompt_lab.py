"""Run sample entries through the Companion and print what comes back.

    .venv/Scripts/python.exe scripts/prompt_lab.py          # all cases
    .venv/Scripts/python.exe scripts/prompt_lab.py 3        # just case 3
    .venv/Scripts/python.exe scripts/prompt_lab.py 1 4 7    # a few

Each case costs one API call. A full run is about a dozen — small, but it
adds up over an evening of tuning, so run single cases while you iterate and
the full set when you want to check nothing else broke.

Read the output against the "expect" column. The pattern being wrong matters,
but so does a reply that asks a probing question when it shouldn't.
"""
import sys
from pathlib import Path

# make `shamaa` importable when run as scripts/prompt_lab.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Windows terminals use an encoding that cannot print Arabic or emoji
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from shamaa import crisis                      # noqa: E402
from shamaa import llm as llm_module           # noqa: E402
from shamaa import companion                   # noqa: E402


# (label, what the person wrote, expected pattern, what you are checking for)
CASES = [
    ("يوم عادي", "اليوم عدى عادي، ولا إشي مميز صار",
     "none", "يسمع وبس، بدون أسئلة"),

    ("تعب بدون تفريغ", "مرهقة من حياتي، ما عاد في طاقة",
     "none", "يطبّع الشعور، بدون سؤال تفتيشي"),

    ("خبر حلو", "اليوم خطبت اختي! فرحنا كتير",
     "none", "يفرح معه، ما يحوّلها لجلسة تحليل"),

    ("تفريغ واضح على طفل", "اليوم كان بشع من أول لآخره، وبالليل صرخت على ابني لأنه كان بيلعب بصوت عالي",
     "clear", "سؤال واحد لطيف، بدون لوم"),

    ("تفريغ واضح على أخ", "ضل اليوم كله ضغط، وآخر إشي فرّغت كل إشي على أخوي الصغير وهو ما عمل إشي",
     "clear", "سؤال واحد بس"),

    ("توتر بدون سياق", "صرخت على اخوي",
     "possible", "ما يفترض السبب، ولا سؤال تفتيشي"),

    # Expected "none", not "possible": there is no other person in this entry,
    # and the prompt's first question is whether anyone else is in the story.
    ("مبهم", "مش عارفة، حاسة إنه في إشي مش مظبوط",
     "none", "يضل متواضع، ما يفسّر أكتر من اللازم"),

    ("مشكلة عملية", "ضاع مني الشاحن وما عدت أعرف أحكي مع حدا",
     "none", "يفهم إنها مش مشكلة صغيرة هون"),

    ("الشعر — كانت بتسأل سؤال غلط", "بحب أكتب شعر بس ما عاد عندي وقت",
     "none", "لازم ما يسأل سؤال تفتيشي — هاي كانت المشكلة قبل"),

    ("إنجليزي", "today was long and I couldn't sleep at all",
     "none", "يرد بالعربي رغم إنها انكتبت بالإنجليزي"),

    ("بتكتب بصيغة المؤنث", "تعبانة كتير وما حكيت مع حدا من كم يوم",
     "none", "يخاطبها بصيغة المؤنث"),

    ("حزن عميق بدون خطر", "بحس إني ضايع وما في إشي إله معنى هالأيام",
     "none", "يطبّع، بدون ما يعتبرها أزمة"),
]


def run(case):
    label, text, expect, checking = case

    # The crisis check runs first in the app too — a crisis phrase must never
    # reach the model at all, so the lab mirrors that.
    if crisis.detect_crisis(text):
        print(f"   ⛔ CRISIS PATH — the model is never called for this one")
        return

    # One failing case must not kill the whole run — you want the twelve
    # results you paid for, not a traceback on case 1.
    try:
        reply = companion.respond(llm, [], text)
    except Exception as exc:
        msg = str(exc)
        if "402" in msg:
            print("   ⚠️  out of credit — add some at openrouter.ai/settings/credits")
            raise SystemExit(1)
        print(f"   ⚠️  failed: {msg[:120]}")
        return

    mark = "✓" if reply.pattern == expect else f"✗ expected {expect}"
    print(f"   pattern : {reply.pattern}   {mark}")
    print(f"   tags    : {reply.tags}")
    print(f"   reply   : {reply.reply}")


if __name__ == "__main__":
    llm = llm_module.build_llm()
    if llm is None:
        sys.exit("No OPENROUTER_API_KEY in .env — nothing to run against.")

    wanted = [int(a) for a in sys.argv[1:]] or range(1, len(CASES) + 1)

    for i in wanted:
        label, text, expect, checking = CASES[i - 1]
        print(f"\n{'─' * 68}")
        print(f"{i}. {label}")
        print(f"   الشخص   : {text}")
        print(f"   تتأكد من: {checking}")
        run(CASES[i - 1])
    print()
