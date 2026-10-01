"""Run Shamaa on a throwaway database seeded with realistic content, for
screenshots and demos.

    .venv/Scripts/python.exe docs/make-demo-data.py
    .venv/Scripts/python.exe docs/make-demo-data.py --lan    # reachable from a phone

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

# ─────────────────────────────────────────────────────────────────────
# WHAT IS REAL HERE, AND WHAT IS NOT
#
# Entries and Companion replies below are REAL: they were written by the
# person using the app, and answered by claude-opus-5 through the live
# Companion. They are copied out of shamaa.db, not composed for the demo.
#
# The crisis card is real by construction — it is fixed text from crisis.py
# and never passes through a model, so what shows here is exactly what the
# app shows anyone.
#
# The one invented line is the Reflector's connecting thread, marked below.
# Its quotes are genuine (they are the person's own sentences, which is the
# whole point of the verbatim guard) — only the sentence tying them together
# was written by hand, because there was no API credit to run the Reflector.
# Say so during the demo.
# ─────────────────────────────────────────────────────────────────────

# ── earlier nights ───────────────────────────────────────────────────
past = [
    (0, "مرهقة من حيااتي",
        "أنا سامعك... مرهقة. كلمة صغيرة بس حاملة كتير.\n\n"
        "مش مستغرب إنك تحسي هيك، جسمك وقلبك صاروا شايلين فوق طاقتهم من زمان، "
        "والإرهاق هاد رد فعل طبيعي على وضع مش طبيعي أبدًا، مش ضعف فيكي.",
        ["إرهاق", "استنزاف نفسي"], "none"),

    (2, "خايفة من الجامعة ومش عارفة ارتب ولا اشي بالجدول وضغط من ظروف الكهربا والنت",
        "الخوف من الجامعة وإنه الجدول مش ماشي — هاد مش قلة تنظيم منك. "
        "لما الكهربا والنت نفسهم مش مضمونين، أي خطة بتنكسر، وهاد مش ذنبك.",
        ["جامعة", "ضغط يومي", "كهربا ونت"], "none"),
]
for offset, mine, reply, tags, pat in past:
    n = (d0 + timedelta(days=offset)).isoformat()
    db.add_entry(TMP, night=n, role="user", text=mine, tags=tags, flags={"pattern": pat})
    db.add_entry(TMP, night=n, role="companion", text=reply)

# ── tonight: the catch, then the crisis path ────────────────────────
# Both of these are real: the entry, and claude-opus-5's answer to it.
db.add_entry(TMP, night=tonight, role="user",
    text="صرخت على اخوي",
    tags=["تفريغ_على_قريب", "غضب", "علاقات_أسرية"], flags={"pattern": "possible"})
db.add_entry(TMP, night=tonight, role="companion",
    text=("سامعك. وقت صرخت عليه… كان صار منه إشي فعليًا، ولا كان الضغط اللي "
          "جامع فيك من اليوم كله لقى طريقه عليه؟"))

db.add_entry(TMP, night=tonight, role="user", text="ما بدي أعيش", tags=["أزمة"])
db.add_entry(TMP, night=tonight, role="crisis",
             text=crisis.crisis_message(first_time=True, gender="f"))

# ── this week's reflection ──────────────────────────────────────────
# Quotes: genuine, lifted word-for-word from the entries above.
# Thread and closing: written by hand. The only invented text in this file.
db.save_reflection(TMP, start,
    [{"night": d0.isoformat(), "text": "مرهقة من حيااتي"},
     {"night": (d0 + timedelta(days=2)).isoformat(),
      "text": "مش عارفة ارتب ولا اشي بالجدول"}],
    "باين إنه التعب هالأسبوع ما كان بس بالجسم — كان كمان بإنه ما في إشي ثابت تبني عليه.",
    "خدي وقتك. الأسبوع الجاي موجود.")

print(f"demo db: {TMP}")

# Pass --lan to let other devices on the same Wi-Fi reach it, for looking at
# the site on a phone. Off by default: binding to every interface means anyone
# on the network can open it, and this app holds someone's journal.
lan = "--lan" in sys.argv
host = "0.0.0.0" if lan else "127.0.0.1"

if lan:
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))          # no packets sent; just asks the OS
        print(f"\nOn your phone, same Wi-Fi:  http://{s.getsockname()[0]}:5001\n")
    except OSError:
        print("\nCould not work out this machine's address on the network.\n")
    finally:
        s.close()

appmod.create_app(llm=None).run(host=host, port=5001, debug=False, use_reloader=False)
