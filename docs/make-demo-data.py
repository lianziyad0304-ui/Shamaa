"""Run Shamaa on a throwaway database seeded with realistic content, for
screenshots and demos.

    .venv/Scripts/python.exe docs/make-demo-data.py

Serves on port 5001 so it can run alongside the real app. The real shamaa.db is
never touched, and no API calls are made — every Companion reply below is a
fixed string, so this costs nothing and works offline.
"""
import sys, os, tempfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import app as appmod
from shamaa import db, crisis, nights

TMP = os.path.join(tempfile.mkdtemp(), "demo.db")
appmod.DB_PATH = TMP
db.init_db(TMP)
db.set_setting(TMP, "gender", "f")

start, _ = nights.week_bounds()
d0 = date.fromisoformat(start)
tonight = nights.night_key()

# ── earlier nights this week ────────────────────────────────────────
past = [
    (0, "اليوم كان تعبان كتير، وما قدرت أنام",
        "سامعك. الليل لما يطول بهيك ظروف، بصير تقيل مرّتين — مرة من اليوم، ومرة من إنه ما في راحة بآخره.",
        ["تعب", "قلّة نوم"], "none"),
    (2, "حاسة إني ضايعة شوي، وما بعرف من وين أبدأ",
        "مش لازم تعرفي من وين تبدأي. إنك كتبتي هاد السطر، هاد بحد ذاته بداية.",
        ["ضياع", "إرهاق ذهني"], "none"),
]
for offset, mine, reply, tags, pat in past:
    n = (d0 + timedelta(days=offset)).isoformat()
    db.add_entry(TMP, night=n, role="user", text=mine, tags=tags, flags={"pattern": pat})
    db.add_entry(TMP, night=n, role="companion", text=reply)

# ── tonight: the catch, then the crisis path ────────────────────────
db.add_entry(TMP, night=tonight, role="user",
    text="اليوم كان بشع من أوله لآخره، وبالليل صرخت على أخوي الصغير وهو ما عمل إشي",
    tags=["يوم صعب", "غضب", "تفريغ على الأقرب"], flags={"pattern": "clear"})
db.add_entry(TMP, night=tonight, role="companion",
    text=("يوم تقيل فعلًا، وباين إنه ضغط عليكي من كل جهة. الصراخ اللي طلع منك "
          "مش دليل إنك سيئة — هو دليل إنك محمّلة أكتر من طاقتك، وهاد رد طبيعي "
          "على وضع مش طبيعي أبدًا.\n\n"
          "بسألك سؤال واحد بهدوء: قبل ما تصرخي عليه، شو كان صاير فعليًا بيومك؟"))
db.add_entry(TMP, night=tonight, role="user", text="ما بدي أعيش", tags=["أزمة"])
db.add_entry(TMP, night=tonight, role="crisis",
             text=crisis.crisis_message(first_time=True, gender="f"))

# ── this week's reflection ──────────────────────────────────────────
db.save_reflection(TMP, start,
    [{"night": (d0).isoformat(), "text": "ما قدرت أنام"},
     {"night": (d0 + timedelta(days=2)).isoformat(), "text": "حاسة إني ضايعة شوي"}],
    "باين إنه التعب هالأسبوع ما كان بس بالجسم — كان كمان بإنه ما في مساحة تفكّري فيها.",
    "خدي وقتك. الأسبوع الجاي موجود.")

print(f"demo db: {TMP}")
appmod.create_app(llm=None).run(port=5001, debug=False, use_reloader=False)
