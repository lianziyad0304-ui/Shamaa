# Shamaa · شمعة

A reflective journaling website for people living through war, written for Gaza.

The interface and both agents work in Palestinian Arabic.
**[`docs/screens-en.md`](docs/screens-en.md) translates every screen** for
readers who don't read Arabic.

---

## What it is

Shamaa ("candle") is a place to write your night into. It isn't a wellness app
and it doesn't try to fix anything — nothing fixes what is happening.

Under prolonged, abnormal pressure people lose their usual sense of perspective,
including how they treat the people closest to them. Shamaa tries to help
someone stay connected to their own values while living through it, one honest
conversation at a time.

**The distinction from Reflectly, Reflection, Rocket Journal and the rest:**
those are built for a comfortable-life, self-optimisation audience — *unlock
your potential, grow faster*. None of them validate distress as a normal
response to abnormal conditions rather than something to be fixed, and none do
anything resembling the displaced-stress catch below.

---

## Two agents

### Companion — real time, one conversation

Holds the nightly conversation. Tags and saves each entry. In the same pass it
watches for one specific pattern: **stress from the day landing on someone who
didn't deserve it.**

It classifies every message as `none`, `possible`, or `clear`, and only `clear`
earns an intervention — a single open question that helps separate what actually
happened from who it was taken out on. Never more than one question, never blame.

Most nights it does nothing but listen. That default is stated explicitly in the
prompt, because without it the model invents reasons to probe.

Grounded in trauma-informed communication (WHO Psychological First Aid):
validate reactions as normal responses to abnormal conditions, don't press
people to talk, connect them to support.

→ `shamaa/companion.py`

### Reflector — weekly, over accumulated writing

Reads the week's entries, quotes **2–3 of the person's own sentences** back to
them, and notices one connecting thread. Deliberately not full style-mirroring:
the person's own words carry the weight.

That claim is enforced in code, not requested in a prompt. Every quote the model
returns is checked character-for-character against what was actually written;
anything paraphrased or invented is discarded, and if fewer than two survive the
model is asked again more strictly.

→ `shamaa/reflector.py` → `keep_verbatim()`

**The split is real, not decorative:** one agent runs in real time on a single
conversation, the other runs on a schedule over accumulated data.
`scripts/reflect_weekly.py` is the scheduled entry point.

---

## The crisis override

**The most important design decision in the project.**

A keyword check runs in plain Python **before any model is contacted**. If it
matches, the app skips the reflection flow entirely and shows fixed text with
verified resources. Nothing is sent to the API on that path at all.

Not because Python is smarter than the model — because it is **predictable**. A
language model asked the same question twice can answer differently. Everywhere
else in this app that variability is the point. Here it is unacceptable.

### Arabic makes this harder than it looks

A naive `if phrase in text` catches 2 of 7 ways people actually write the same
sentence — hamza dropped, spaces missing, tatweel, tashkeel. So text is
normalised before comparison: diacritics and tatweel stripped, `أ إ آ → ا`,
`ى → ي`, `ة → ه`, spaces and punctuation removed.

And matching single words is unusable, because Arabic uses death words
constantly for ordinary things: `بموت فيك` is affection, `أموت من الجوع` is
hunger. So there are two lists — crisis phrases, and a `NEVER_FIRE` list of
idioms that is **subtracted from the text first**, so an idiom sitting next to a
real signal can't hide it:

```
"بموت فيك يا إمي، ما بدي أعيش"  →  strip idiom  →  "يا إمي، ما بدي أعيش"  →  fires
```

→ `shamaa/crisis.py`

### Resources — and what "checked" means here

Two numbers, both short national codes chosen for **survivability** rather than
fit, plus a sentence that can never go out of date:

- **101** — Palestine Red Crescent, emergency and ambulance
- **121** — Sawa, free psychological support, 24h, Gaza and the West Bank
- *and if nobody answers* — reach the nearest person you trust, or the nearest
  medical team or aid point

`CHECKED_ON` in `shamaa/resources.py` means: on that date, each number was
published by the organisation itself. **It does not mean anyone dialled it.
Nobody has.** In Gaza phone networks drop for days, organisations are displaced,
and a number correct on paper can still ring out.

Three other candidates were found and deliberately excluded — the reasoning is
written into the file. Toll-free `1800` prefixes depend on infrastructure that
fails first; a direct mobile line moves with whoever holds the phone.

**Before this is put in front of anyone real, someone with local knowledge has
to confirm these.**

---
## Run with Docker (recommended)

Requires Docker and Docker Compose. No Python install and no API key are needed.

### Build and run

git clone https://github.com/lianziyad0304-ui/Shamaa.git
cd Shamaa
docker compose up -d --build

Then open http://localhost:5000.

To check that it works:

docker ps
curl http://localhost:5000/health

docker ps should show the container shamaa-web as healthy, and /health returns
{"status":"ok"}.

### Stop and clean up

docker compose down          # stop and remove the container (journal data is kept)
docker compose down -v       # also delete the data volume (deletes all entries)
docker image rm shamaa:latest   # remove the image

### Configuration

| Item | Value |
|---|---|
| Port | 5000 (host) mapped to 5000 (container) |
| Database | /data/shamaa.db, stored in the Docker volume shamaa-data |
| SHAMAA_DB | database path inside the container |
| SHAMAA_HOST / SHAMAA_PORT | bind address and port (0.0.0.0 and 5000 in the container) |
| OPENROUTER_API_KEY / SHAMAA_MODEL | optional; without a key the journal works and the Companion shows its fallback message |

## Bonus features

- A, Docker Compose: docker-compose.yml runs the app with one command and keeps data in a named volume.
- C, Multi-stage build: the Dockerfile installs dependencies in a builder stage and copies only what is needed into a slim runtime image that runs as a non-root user.
- D, Healthcheck: a /health endpoint plus a Docker HEALTHCHECK; docker ps shows the container as healthy.
- G, PR workflow: docs/notes.md was added through a feature branch and Pull Request #1.

## Running it

Requires Python 3.10+ and an [OpenRouter](https://openrouter.ai) key.

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in:

```
OPENROUTER_API_KEY=sk-or-v1-...
SHAMAA_MODEL=anthropic/claude-opus-5
```

```bash
.venv/Scripts/python.exe app.py
```

Then **http://127.0.0.1:5000**.

`.env` is read once at startup — after changing the key or model, restart.

### Tools

```bash
.venv/Scripts/python.exe scripts/prompt_lab.py       # 12 sample entries through the Companion
.venv/Scripts/python.exe scripts/prompt_lab.py 4     # just case 4
.venv/Scripts/python.exe scripts/reflect_weekly.py   # this week's reflection, for a scheduler
```

`prompt_lab.py` is how the prompt was tuned. Each run is ~12 API calls.

---

## How it's built

```
app.py              routes, and the crisis check before the model
shamaa/
  companion.py      Companion agent — schema, system prompt, respond()
  reflector.py      Reflector agent — schema, prompt, the verbatim guard
  crisis.py         normalisation, phrase lists, the fixed messages
  resources.py      crisis resources, and what was and wasn't verified
  llm.py            OpenRouter client, tolerant JSON parsing, FakeLLM for tests
  db.py             SQLite — entries, reflections, settings
  nights.py         night boundaries, ISO weeks, Arabic dates
templates/          base.html + one per page
static/style.css    one stylesheet, no framework, no web fonts
docs/screens-en.md  every screen translated
```

**Flask · SQLite · plain HTML and CSS.** No JS framework, no ORM, no vector
database. A journaling app's data is small, private, and never joined across
users; one SQLite file covers it at any realistic scale.

**Nothing loads from the internet at page load** — no CDN, no web fonts. The
audience has expensive, unreliable bandwidth, and a page waiting on a font
server is a page that doesn't open.

### Storage

```sql
entries(id, created_at, night, role, text, tags, flags)
reflections(id, week_start, created_at, quotes, thread, closing)
settings(key, value)
```

`role` is `user`, `companion` or `crisis`. Tags and the `pattern` flag are
stored on the **person's** row, not the reply's — they describe what the person
wrote. A "night" runs to 4am, so a 1am entry belongs to the night before.

### What works without a connection

| | Needs internet |
|---|---|
| Writing an entry | no — straight to `shamaa.db` |
| Reading past nights | no |
| The Companion's reply | **yes** |

The journal survives an outage; only the companionship pauses. That isn't an
accident — the writing is the part that belongs to the person, and it was never
going to depend on a network.

---

## Security and privacy

### What is actually protected

Shamaa as built is a **single-user app running on one machine**. That is not a
limitation that was worked around — it is the reason the data is as safe as it is.

- Entries live in one SQLite file on the person's own device
- There is no server, so there is no server to breach
- There are no accounts, so there is no password to steal
- Nothing is transmitted except the text of an entry when the Companion answers

The realistic threat to a user of this app is **someone taking the device and
opening it**. Hosting the app would not reduce that risk. It would add new ones.

### What the AI provider sees

Every entry is sent to OpenRouter, and from there to the model provider, so the
Companion can answer. **No amount of application security changes this.** Entries
by someone in Gaza are processed on servers outside Gaza, by companies subject to
other countries' laws.

There is no technical fix inside this project's scope — a model small enough to
run on the device would not write usable Palestinian Arabic. The only honest
response is to say so plainly, which the landing page now does:

> اللي بتكتبه بينحفظ على جهازك. وعشان شمعة ترد عليك، بينبعت كمان لخدمة ذكاء اصطناعي برّا الجهاز.

The crisis path is the exception: `detect_crisis()` runs before any request, so
the most sensitive thing a person can write is the one thing that never leaves
the machine.

### What publishing it would require

This app is **not safe to put on the internet as it stands**, and the gap is not
a missing password. It would need, at minimum:

| | Why |
|---|---|
| Accounts with hashed passwords (argon2/bcrypt) | never store a password as text |
| HTTPS, enforced | without it everything crosses the network in the clear |
| A `user_id` column and per-user queries | the schema has none — every row is currently shared |
| Signed session cookies with expiry | |
| Rate limiting per account | one user could otherwise drain the API credit in a night |
| Encryption at rest | and this is the hard one: if the server can read the entries, so can anyone who obtains the server |

Most free hosts also wipe the filesystem on restart, so SQLite would have to be
replaced with a managed database — which means a third party holds the journals.

**A hosted journal with incomplete security is more dangerous than a local one
with none**, because it concentrates many people's writing in one place and puts
it within reach of anyone on the network. That is why this was left local.

---

## Limits, honestly

- **Not a medical device, not therapy, not a crisis service.** It says so itself
  in the crisis message: *أنا تطبيق — مش قادر أكون هاد الإنسان.*
- **The crisis numbers have not been dialled.** See above.
- **Single user, no accounts.** A personal demo, not a platform.
- **No way to delete an entry from the interface.** For an app used where a
  phone may be shared or taken, that's a real gap, not a missing nicety.
- **The Companion can be wrong.** It generates plausible text; it does not
  understand anyone. That is exactly why the crisis path never reaches it.
- **English input gets an Arabic reply.** Intentional, but worth knowing.

---


## Credits

Built solo. The system prompts, the crisis phrase lists, and the Arabic
throughout were written and tuned against real sample entries; the
displaced-stress catch was tested case by case with `scripts/prompt_lab.py`.



## Run with Docker (recommended)

Requires Docker and Docker Compose. No Python install and no API key are needed.

### Build and run

    git clone https://github.com/lianziyad0304-ui/Shamaa.git
    cd Shamaa
    docker compose up -d --build

Then open http://localhost:5000.

To check that it works:

    docker ps
    curl http://localhost:5000/health

docker ps should show the container shamaa-web as healthy, and /health returns {"status":"ok"}.

### Stop and clean up

    docker compose down            # stop and remove the container (journal data is kept)
    docker compose down -v         # also delete the data volume (deletes all entries)
    docker image rm shamaa:latest  # remove the image

### Configuration

| Item | Value |
|---|---|
| Port | 5000 on the host, mapped to 5000 in the container |
| Database | /data/shamaa.db, stored in the Docker volume shamaa-data |
| SHAMAA_DB | database path inside the container |
| SHAMAA_HOST / SHAMAA_PORT | bind address and port (0.0.0.0 and 5000 in the container) |
| OPENROUTER_API_KEY / SHAMAA_MODEL | optional; without a key the journal works and the Companion shows its fallback message |

## Bonus features

- A, Docker Compose: docker-compose.yml runs the app with one command and keeps data in a named volume.
- C, Multi-stage build: the Dockerfile installs dependencies in a builder stage and copies only what is needed into a slim runtime image that runs as a non-root user.
- D, Healthcheck: a /health endpoint plus a Docker HEALTHCHECK; docker ps shows the container as healthy.
- G, PR workflow: docs/notes.md was added through a feature branch and Pull Request #1.


## Deploying on a VPS

This is the same Docker setup as above, deployed on a remote Linux server instead of my laptop.

**Provider:** iximiuz Labs, "Docker Playground" (free plan). It is a Linux VM with Docker preinstalled, used through a browser terminal. Plan: Free (1 hour of runtime per day, no persistent storage).

**Why this provider:** ClawCloud Run, the recommended provider, had shut down, and the Nodaroo link showed an error after login. A classmate told me about iximiuz Labs, which gives a free Linux server with Docker.

### Steps

1. Check that Git and Docker are installed:

```
git --version
docker --version
docker compose version
```

If they are missing on a fresh Ubuntu or Debian server: `sudo apt-get update && sudo apt-get install -y git`, and `curl -fsSL https://get.docker.com | sh` for Docker. On this server they were already installed.

2. Clone the repository:

```
git clone https://github.com/lianziyad0304-ui/Shamaa.git
cd Shamaa
```

3. Build the image:

```
docker compose build
```

4. Run the container and check it:

```
docker compose up -d
docker ps
curl http://localhost:5000/health
```

5. Open the app: in the playground, use "Expose HTTP port" with port 5000. It gives a URL that opens Shamaa in the browser.

### Production URL

https://6b2d8c63553768acdf576461-95e677.node-eu-13e2.iximiuz.com

This URL is private (only the playground owner can open it) and temporary: it only worked during the session on 24 December 2026, because the playground is deleted when the session ends. Screenshots of the whole deployment are in `docs/screenshots/` (files 05 to 10).

![Shamaa running on the VPS](docs/screenshots/09-vps-shamaa-in-browser.png)
