from pathlib import Path

from flask import Flask, request, render_template, redirect
from shamaa import db, nights, companion
from shamaa import llm as llm_module

llm = llm_module.build_llm()
DB_PATH = Path(__file__).parent / "shamaa.db"


def create_app():
    app = Flask(__name__)
    db.init_db(DB_PATH)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/tonight", methods=["GET", "POST"])
    def tonight():
        night = nights.night_key()

        if request.method == "GET":
            messages = db.entries_for_night(DB_PATH, night)
            return render_template("tonight.html", messages=messages)

        elif request.method == "POST":
            text = request.form["message"]

            history = db.entries_for_night(DB_PATH, night)
            db.add_entry(DB_PATH, night=night, role="user", text=text)

            reply = companion.respond(llm, history, text)
            db.add_entry(
                DB_PATH, night=night, role="companion", text=reply.reply,
                tags=reply.tags, flags={"pattern": reply.pattern},
            )
            return redirect("/tonight")

    @app.route("/week")
    def week():
        return render_template("week.html")

    @app.route("/history")
    def history():
        nights_list = db.all_nights(DB_PATH)
        return render_template("history.html", nights=nights_list)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)