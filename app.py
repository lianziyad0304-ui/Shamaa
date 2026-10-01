from pathlib import Path

from flask import Flask, request, render_template, redirect
from shamaa import crisis, db, nights, companion, reflector, strings
from shamaa import llm as llm_module


DB_PATH = Path(__file__).parent / "shamaa.db"

# Shown when the Companion cannot answer — no internet, no credit, API down.
# The entry is still saved either way; only the reply is missing.
COMPANION_UNAVAILABLE = {
    "m": ("ما قدرت أرد عليك هلّق — يمكن النت ضعيف أو في مشكلة بسيطة عندي. "
          "بس كل اللي كتبته محفوظ، وأنا هون لما ترجع."),
    "f": ("ما قدرت أرد عليكِ هلّق — يمكن النت ضعيف أو في مشكلة بسيطة عندي. "
          "بس كل اللي كتبتيه محفوظ، وأنا هون لما ترجعي."),
}
COMPANION_UNAVAILABLE_NEUTRAL = (
    "ما قدرت أرد هلّق — يمكن النت ضعيف أو في مشكلة بسيطة عندي. "
    "بس كل الكلام محفوظ، والمساحة ضايلة مفتوحة."
)


def create_app(llm=None):
    if llm is None:
        llm = llm_module.build_llm()

    app = Flask(__name__)
    db.init_db(DB_PATH)

    @app.context_processor
    def interface_language():
        """Every template gets `t` (its strings) and `fmt_date` in the chosen
        language. The choice lives in the settings table, same as gender."""
        code = db.get_setting(DB_PATH, "lang", strings.DEFAULT)
        return {
            "lang": code,
            "t": strings.for_lang(code),
            "fmt_date": nights.arabic_date if code == "ar" else nights.english_date,
        }

    @app.route("/lang/<code>")
    def set_language(code):
        if code in strings.STRINGS:
            db.set_setting(DB_PATH, "lang", code)
        # Only ever return to a path on this site — never follow an outside
        # referrer, which would let another page bounce someone through here.
        back = request.referrer or "/"
        if not back.startswith(request.host_url):
            back = "/"
        return redirect(back)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/setup", methods=["GET", "POST"])
    def setup():
        if request.method == "POST":
            choice = request.form.get("gender")
            if choice in ("m", "f"):
                db.set_setting(DB_PATH, "gender", choice)
                return redirect("/tonight")
        return render_template("setup.html")

    @app.route("/tonight", methods=["GET", "POST"])
    def tonight():
        gender = db.get_setting(DB_PATH, "gender")
        if gender is None:
            return redirect("/setup")

        night = nights.night_key()

        if request.method == "GET":
            messages = db.entries_for_night(DB_PATH, night)
            return render_template("tonight.html", messages=messages)

        text = request.form["message"]
        history = db.entries_for_night(DB_PATH, night)

        # ─── Crisis check runs BEFORE the model. Always. ───
        # Nothing is sent to the API on this path. The response is fixed text
        # from crisis.py, so it cannot vary, drift, or be talked around.
        if crisis.detect_crisis(text):
            db.add_entry(DB_PATH, night=night, role="user", text=text, tags=["أزمة"])
            seen_already = any(e["role"] == "crisis" for e in history)
            db.add_entry(
                DB_PATH, night=night, role="crisis",
                text=crisis.crisis_message(first_time=not seen_already, gender=gender),
            )
            return redirect("/tonight")

        entry_id = db.add_entry(DB_PATH, night=night, role="user", text=text)

        try:
            reply = companion.respond(llm, history, text)
        except Exception as exc:
            app.logger.warning("companion failed: %s", exc)
            db.add_entry(
                DB_PATH, night=night, role="companion",
                text=COMPANION_UNAVAILABLE.get(gender, COMPANION_UNAVAILABLE_NEUTRAL),
            )
        else:
            db.update_entry(DB_PATH, entry_id,
                            tags=reply.tags, flags={"pattern": reply.pattern})
            db.add_entry(DB_PATH, night=night, role="companion", text=reply.reply)

        return redirect("/tonight")

    @app.route("/week", methods=["GET", "POST"])
    def week():
        start, end = nights.week_bounds()
        entries = db.user_entries_between(DB_PATH, start, end)

        if request.method == "POST":
            try:
                result = reflector.reflect(llm, entries)
            except Exception as exc:
                app.logger.warning("reflector failed: %s", exc)
                result = None
            if result:
                db.save_reflection(
                    DB_PATH, start,
                    [q.model_dump() for q in result.quotes],
                    result.thread, result.closing,
                )
            return redirect("/week")

        return render_template(
            "week.html",
            reflection=db.get_reflection(DB_PATH, start),
            entry_count=len(entries),
            start=start, end=end,
        )

    @app.route("/history")
    def history():
        # newest night first, each with only what the person wrote
        past = [
            (night, [e for e in db.entries_for_night(DB_PATH, night)
                     if e["role"] == "user"])
            for night in db.all_nights(DB_PATH)
        ]
        return render_template("history.html", past=past)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
